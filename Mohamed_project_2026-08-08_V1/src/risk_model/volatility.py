import numpy as np


def rolling_volatility(returns, window=21, annualize=True):
    result = returns.rolling(window).std()
    return result * np.sqrt(252) if annualize else result
