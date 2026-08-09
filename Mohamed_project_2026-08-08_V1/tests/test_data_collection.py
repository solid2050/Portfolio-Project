import pandas as pd
from src.data_collection.build_portfolio import equal_weights, validate_weights


def test_equal_weights_sum_to_one():
    weights = equal_weights(["A", "B", "C"])
    assert weights.sum() == 1
    assert len(weights) == 3


def test_validate_weights():
    result = validate_weights({"A": 2, "B": 2}, ["A", "B"])
    assert result.sum() == 1
