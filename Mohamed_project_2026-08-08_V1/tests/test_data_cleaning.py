import numpy as np
import pandas as pd
from src.data_cleaning.returns import log_returns, weighted_portfolio_returns
from src.data_cleaning.missing_data import handle_missing_values


def test_log_returns():
    prices = pd.DataFrame({"A": [100, 110]}, index=pd.date_range("2024-01-01", periods=2))
    result = log_returns(prices)
    assert np.isclose(result.iloc[0, 0], np.log(1.1))


def test_missing_data_drop():
    prices = pd.DataFrame({"A": [1, None, 3], "B": [1, 2, 3]})
    assert len(handle_missing_values(prices, "drop")) == 2


def test_weighted_returns():
    returns = pd.DataFrame({"A": [0.1], "B": [0.0]})
    result = weighted_portfolio_returns(returns, {"A": 0.5, "B": 0.5})
    assert np.isclose(result.iloc[0], 0.05)
