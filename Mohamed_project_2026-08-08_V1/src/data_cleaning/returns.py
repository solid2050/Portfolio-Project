import numpy as np
import pandas as pd


def simple_returns(prices):
    return prices.pct_change().dropna(how="all")


def log_returns(prices):
    return np.log(prices).diff().dropna(how="all")


def weighted_portfolio_returns(returns, weights):
    weights = pd.Series(weights).reindex(returns.columns).fillna(0)
    weights = weights / weights.sum()
    return returns.mul(weights, axis=1).sum(axis=1).rename("portfolio_return")
