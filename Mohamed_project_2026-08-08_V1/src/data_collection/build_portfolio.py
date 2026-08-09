import pandas as pd


def equal_weights(tickers):
    return pd.Series(1 / len(tickers), index=tickers, name="weight")


def validate_weights(weights, tickers, allow_long_short=False):
    weights = pd.Series(weights, dtype=float).reindex(tickers).fillna(0.0)
    if not allow_long_short and (weights < 0).any():
        raise ValueError("Negative weights require allow_long_short=True")
    if weights.abs().sum() == 0:
        raise ValueError("Weights cannot all be zero")
    return weights / weights.sum()
