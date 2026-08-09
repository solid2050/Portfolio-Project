import pandas as pd


def apply_shock(prices, shocks):
    shocks = pd.Series(shocks).reindex(prices.columns).fillna(0.0)
    return prices.iloc[-1].mul(1 + shocks)


def portfolio_stress_value(prices, weights, initial_value, shocks):
    shocked = apply_shock(prices, shocks)
    weights = pd.Series(weights).reindex(prices.columns).fillna(0)
    weights = weights / weights.sum()
    return float(initial_value * (shocked / prices.iloc[-1]).mul(weights).sum())
