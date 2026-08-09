"""Application entry point for the portfolio data and risk pipeline."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from src.config.settings import (
    END_DATE,
    INITIAL_VALUE,
    MARKET_INDEX,
    PHASE2_DIR,
    PHASE3_DIR,
    RAW_DIR,
    START_DATE,
    TICKERS,
)
from src.data_collection.build_portfolio import equal_weights
from src.data_collection.download_prices import (
    download_adjusted_prices,
    download_market_index,
)
from src.data_collection.validate_tickers import validate_tickers
from src.data_cleaning.cleaning import clean_price_data
from src.risk_model.var_model import historical_var
from src.risk_model.volatility import rolling_volatility
from src.utils.io_helpers import save_csv
from src.utils.logger import get_logger
from src.utils.validators import validate_date_range, validate_positive_value


LOGGER = get_logger(__name__)


def run_pipeline(
    start: str = START_DATE,
    end: str = END_DATE,
    tickers: list[str] | None = None,
    initial_value: float = INITIAL_VALUE,
    winsorize: bool = False,
) -> dict[str, pd.DataFrame | pd.Series]:
    """Run data collection, cleaning, portfolio return, and risk calculations."""
    tickers = tickers or TICKERS
    tickers = list(dict.fromkeys(tickers))

    validate_date_range(start, end)
    validate_positive_value(initial_value, "initial_value")

    validation = validate_tickers(tickers)
    if validation["invalid"]:
        raise ValueError(f"Invalid tickers: {validation['invalid']}")

    LOGGER.info("Validated tickers: %s", ", ".join(validation["valid"]))

    weights = equal_weights(tickers)

    prices = download_adjusted_prices(
        tickers=tickers,
        start=start,
        end=end,
        output_path=RAW_DIR / "adjusted_prices.csv",
    )

    market_index = download_market_index(
        index_ticker=MARKET_INDEX,
        start=start,
        end=end,
        output_path=RAW_DIR / "market_index.csv",
    )

    cleaned = clean_price_data(
        prices=prices,
        weights=weights,
        stale_days=5,
        winsorize=winsorize,
    )

    portfolio_returns = cleaned["portfolio_returns"]
    volatility = rolling_volatility(portfolio_returns, window=21)
    portfolio_value = (
        1.0 + portfolio_returns
    ).cumprod().mul(initial_value).rename("portfolio_value")
    daily_pnl = portfolio_value.diff().rename("daily_pnl")
    daily_returns = portfolio_value.pct_change().rename("daily_return")
    var_95 = historical_var(
        portfolio_returns,
        confidence=0.95,
        value=initial_value,
    )

    save_csv(cleaned["prices_clean"], PHASE2_DIR / "clean_prices.csv")
    save_csv(cleaned["returns_clean"], PHASE2_DIR / "log_returns.csv")
    save_csv(portfolio_returns, PHASE2_DIR / "portfolio_returns.csv")
    save_csv(volatility, PHASE3_DIR / "rolling_volatility.csv")
    save_csv(portfolio_value, PHASE3_DIR / "portfolio_value.csv")
    save_csv(daily_pnl, PHASE3_DIR / "daily_pnl.csv")
    save_csv(daily_returns, PHASE3_DIR / "daily_returns.csv")
    save_csv(
        pd.Series({"historical_var_95": var_95}),
        PHASE3_DIR / "var_metrics.csv",
    )

    LOGGER.info("Pipeline completed successfully")
    LOGGER.info("Historical 95%% VaR: %.2f", var_95)

    return {
        "prices_raw": prices,
        "market_index": market_index,
        "prices_clean": cleaned["prices_clean"],
        "returns_clean": cleaned["returns_clean"],
        "portfolio_returns": portfolio_returns,
        "rolling_volatility": volatility,
        "portfolio_value": portfolio_value,
        "daily_pnl": daily_pnl,
        "daily_returns": daily_returns,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the portfolio data and risk pipeline"
    )
    parser.add_argument("--start", default=START_DATE)
    parser.add_argument("--end", default=END_DATE)
    parser.add_argument("--tickers", nargs="+", default=TICKERS)
    parser.add_argument("--initial-value", type=float, default=INITIAL_VALUE)
    parser.add_argument(
        "--winsorize",
        action="store_true",
        help="Winsorize extreme log returns before aggregation",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    run_pipeline(
        start=args.start,
        end=args.end,
        tickers=args.tickers,
        initial_value=args.initial_value,
        winsorize=args.winsorize,
    )


if __name__ == "__main__":
    main()