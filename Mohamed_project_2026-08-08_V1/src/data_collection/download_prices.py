from pathlib import Path
import pandas as pd
import yfinance as yf


def download_adjusted_prices(tickers, start, end, output_path: Path | None = None):
    raw = yf.download(tickers, start=start, end=end, auto_adjust=False, progress=False, threads=True)
    if raw.empty:
        raise ValueError("No price data returned")
    prices = raw["Adj Close"] if isinstance(raw.columns, pd.MultiIndex) else raw[["Adj Close"]]
    prices = prices.rename(columns={"Adj Close": tickers[0]} if len(tickers) == 1 else {})
    prices.index = pd.to_datetime(prices.index).tz_localize(None)
    prices = prices.reindex(columns=tickers).sort_index()
    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        prices.to_csv(output_path)
    return prices


def download_market_index(index_ticker, start, end, output_path=None):
    return download_adjusted_prices([index_ticker], start, end, output_path)
