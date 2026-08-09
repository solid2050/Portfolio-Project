"""Three-phase daily portfolio data pipeline.

Phase 1: collect adjusted prices, index prices, metadata, and optional risk-free data.
Phase 2: clean prices/returns and calculate a weighted portfolio return series.
Phase 3: construct a portfolio with configurable weights and rebalancing.

Example:
    python portfolio_pipeline.py --start 2020-01-01 --end 2025-12-31
"""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
import yfinance as yf

DEFAULT_TICKERS = ["AAPL", "MSFT", "NVDA", "JPM", "XOM", "AMZN", "META", "GOOGL", "TSLA", "UNH"]


def _download_close(symbols: list[str], start: str, end: str, field: str) -> pd.DataFrame:
    raw = yf.download(
        symbols, start=start, end=end, auto_adjust=False,
        progress=False, group_by="column", actions=False, threads=True
    )
    if raw.empty:
        raise ValueError("No data was downloaded. Check tickers, dates, or the data source.")
    if isinstance(raw.columns, pd.MultiIndex):
        if field not in raw.columns.get_level_values(0):
            raise KeyError(f"{field} is unavailable in the downloaded response")
        out = raw[field].copy()
    else:
        out = raw[[field]].copy()
        out.columns = symbols[:1]
    out.index = pd.to_datetime(out.index).tz_localize(None)
    return out.sort_index().reindex(columns=symbols)


def _download_yahoo_metadata(tickers: list[str]) -> pd.DataFrame:
    rows = []
    for ticker in tickers:
        try:
            info = yf.Ticker(ticker).get_info()
            rows.append({
                "ticker": ticker,
                "sector": info.get("sector"),
                "industry": info.get("industry"),
                "market_cap": info.get("marketCap"),
            })
        except Exception:
            rows.append({"ticker": ticker, "sector": None, "industry": None, "market_cap": None})
    return pd.DataFrame(rows).set_index("ticker")


def phase1_collect(
    tickers: list[str], start: str, end: str, market_index: str = "^GSPC",
    weights: Optional[dict[str, float]] = None, include_metadata: bool = False,
    risk_free_ticker: Optional[str] = None,
) -> dict[str, pd.DataFrame]:
    """Collect raw Phase 1 datasets from Yahoo Finance."""
    prices = _download_close(tickers, start, end, "Adj Close")
    index_prices = _download_close([market_index], start, end, "Adj Close")
    daily_returns = prices.pct_change()

    if weights is None:
        weights = {ticker: 1 / len(tickers) for ticker in tickers}
    weights_s = pd.Series(weights, dtype=float).reindex(tickers).fillna(0.0)
    if not np.isclose(weights_s.sum(), 1.0):
        weights_s = weights_s / weights_s.sum()

    result = {
        "prices_raw": prices,
        "simple_returns_raw": daily_returns,
        "index_prices_raw": index_prices,
        "weights": weights_s.to_frame("weight"),
    }
    if include_metadata:
        result["metadata"] = _download_yahoo_metadata(tickers)
    if risk_free_ticker:
        result["risk_free_raw"] = _download_close([risk_free_ticker], start, end, "Adj Close")
    return result


def _remove_stale_prices(prices: pd.DataFrame, stale_days: int = 5) -> pd.DataFrame:
    """Remove dates on which an asset has unchanged prices for stale_days sessions."""
    unchanged = prices.pct_change().abs().eq(0)
    stale = unchanged.rolling(stale_days, min_periods=stale_days).sum().ge(stale_days)
    return prices.mask(stale).dropna(how="any")


def phase2_clean(
    prices: pd.DataFrame, weights: pd.Series, stale_days: int = 5,
    winsorize: bool = False, winsor_limits: tuple[float, float] = (0.01, 0.99),
    volatility_window: int = 21,
) -> dict[str, pd.DataFrame | pd.Series]:
    """Clean prices, calculate log returns, portfolio returns, and rolling volatility."""
    prices = prices.sort_index().replace([np.inf, -np.inf], np.nan)
    prices = _remove_stale_prices(prices, stale_days=stale_days)
    prices = prices.dropna(axis=1, how="all").dropna(how="any")

    log_returns = np.log(prices).diff().dropna()
    if winsorize:
        lo = log_returns.quantile(winsor_limits[0])
        hi = log_returns.quantile(winsor_limits[1])
        log_returns = log_returns.clip(lo, hi, axis="columns")

    weights = weights.reindex(log_returns.columns).fillna(0.0)
    weights = weights / weights.sum()
    portfolio_returns = log_returns.mul(weights, axis="columns").sum(axis=1).rename("portfolio_return")
    rolling_volatility = portfolio_returns.rolling(volatility_window).std().mul(np.sqrt(252)).rename("rolling_volatility")

    return {
        "prices_clean": prices,
        "log_returns_clean": log_returns,
        "portfolio_returns": portfolio_returns,
        "rolling_volatility": rolling_volatility,
    }


def _weights_for_option(
    prices: pd.DataFrame, option: str, user_weights: Optional[pd.Series] = None,
    market_caps: Optional[pd.Series] = None,
) -> pd.Series:
    tickers = prices.columns
    if option == "equal":
        w = pd.Series(1 / len(tickers), index=tickers)
    elif option == "user":
        if user_weights is None:
            raise ValueError("user_weights is required when option='user'")
        w = user_weights.reindex(tickers).fillna(0.0)
    elif option == "market_cap":
        if market_caps is None:
            raise ValueError("market_caps is required when option='market_cap'")
        w = market_caps.reindex(tickers).fillna(0.0)
    else:
        raise ValueError("option must be 'equal', 'user', or 'market_cap'")
    if np.isclose(w.sum(), 0):
        raise ValueError("Portfolio weights sum to zero")
    return w / w.sum()


def phase3_construct(
    prices: pd.DataFrame, initial_value: float = 100_000.0,
    option: str = "equal", user_weights: Optional[pd.Series] = None,
    market_caps: Optional[pd.Series] = None, rebalance: str = "M",
) -> dict[str, pd.DataFrame | pd.Series]:
    """Construct daily portfolio value, P&L, returns, and realized holdings."""
    prices = prices.dropna(how="any").sort_index()
    target_weights = _weights_for_option(prices, option, user_weights, market_caps)
    rebalance_dates = prices.groupby(prices.index.to_period(rebalance)).head(1).index

    shares = pd.Series(0.0, index=prices.columns)
    values, holdings = [], []
    for date, row in prices.iterrows():
        if date in rebalance_dates or not holdings:
            current_value = float((shares * row).sum()) if holdings else initial_value
            shares = current_value * target_weights / row
        current_holdings = shares * row
        holdings.append(current_holdings)
        values.append(current_holdings.sum())

    value = pd.Series(values, index=prices.index, name="portfolio_value")
    pnl = value.diff().rename("daily_pnl")
    returns = value.pct_change().rename("daily_return")
    return {
        "portfolio_value": value,
        "daily_pnl": pnl,
        "daily_returns": returns,
        "holdings_value": pd.DataFrame(holdings, index=prices.index),
        "target_weights": target_weights.to_frame("weight"),
    }


def save_outputs(outputs: dict[str, dict], directory: str = "data/processed") -> None:
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    for phase_outputs in outputs.values():
        for name, obj in phase_outputs.items():
            if isinstance(obj, pd.Series):
                obj.to_csv(path / f"{name}.csv", header=True)
            elif isinstance(obj, pd.DataFrame):
                obj.to_csv(path / f"{name}.csv")


def run_pipeline(start: str, end: str, tickers: Optional[list[str]] = None) -> dict:
    tickers = tickers or DEFAULT_TICKERS
    phase1 = phase1_collect(tickers, start, end, include_metadata=True)
    phase2 = phase2_clean(phase1["prices_raw"], phase1["weights"]["weight"], winsorize=False)
    phase3 = phase3_construct(phase2["prices_clean"], initial_value=100_000, option="equal", rebalance="M")
    outputs = {"phase1": phase1, "phase2": phase2, "phase3": phase3}
    save_outputs(outputs)
    return outputs


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", default="2020-01-01")
    parser.add_argument("--end", default=pd.Timestamp.today().strftime("%Y-%m-%d"))
    parser.add_argument("--tickers", nargs="+", default=DEFAULT_TICKERS)
    args = parser.parse_args()
    run_pipeline(args.start, args.end, args.tickers)
