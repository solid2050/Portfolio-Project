import numpy as np


def historical_var(returns, confidence=0.95, value=1.0):
    return float(-np.quantile(returns.dropna(), 1 - confidence) * value)


def parametric_var(returns, confidence=0.95, value=1.0):
    z = {0.90: 1.2816, 0.95: 1.6449, 0.99: 2.3263}[confidence]
    return float((z * returns.std() - returns.mean()) * value)
