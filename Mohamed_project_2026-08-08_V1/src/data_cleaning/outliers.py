import pandas as pd


def remove_stale_prices(prices, stale_days=5):
    unchanged = prices.pct_change().abs().eq(0)
    stale = unchanged.rolling(stale_days).sum().ge(stale_days)
    return prices.mask(stale).dropna(how="any")


def winsorize_returns(returns, lower=0.01, upper=0.99):
    low, high = returns.quantile(lower), returns.quantile(upper)
    return returns.clip(low, high, axis="columns")
