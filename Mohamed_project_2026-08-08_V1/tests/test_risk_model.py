import numpy as np
import pandas as pd
from src.risk_model.volatility import rolling_volatility
from src.risk_model.var_model import historical_var
from src.risk_model.stress_testing import portfolio_stress_value


def test_rolling_volatility():
    returns = pd.Series([0.01, -0.01, 0.02, -0.02])
    result = rolling_volatility(returns, window=2, annualize=False)
    assert result.notna().sum() == 3


def test_historical_var_is_positive_for_losses():
    returns = pd.Series([-0.10, -0.05, 0.01, 0.02])
    assert historical_var(returns, confidence=0.95) > 0


def test_stress_value():
    prices = pd.DataFrame({"A": [100], "B": [100]})
    value = portfolio_stress_value(prices, {"A": 0.5, "B": 0.5}, 1000, {"A": -0.1, "B": 0.0})
    assert np.isclose(value, 950)
