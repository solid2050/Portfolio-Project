from .missing_data import align_trading_dates, handle_missing_values
from .outliers import remove_stale_prices, winsorize_returns
from .returns import log_returns, weighted_portfolio_returns


def clean_price_data(prices, weights, stale_days=5, winsorize=False):
    clean_prices = align_trading_dates(prices)
    clean_prices = remove_stale_prices(clean_prices, stale_days)
    clean_prices = handle_missing_values(clean_prices, "drop")
    returns = log_returns(clean_prices)
    if winsorize:
        returns = winsorize_returns(returns)
    portfolio_returns = weighted_portfolio_returns(returns, weights)
    return {
        "prices_clean": clean_prices,
        "returns_clean": returns,
        "portfolio_returns": portfolio_returns,
    }
