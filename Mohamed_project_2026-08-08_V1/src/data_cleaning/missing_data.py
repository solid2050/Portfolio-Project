import pandas as pd


def align_trading_dates(prices, how="inner"):
    return prices.sort_index().dropna(how="all").dropna(how=how)


def handle_missing_values(prices, method="drop"):
    if method == "drop":
        return prices.dropna(how="any")
    if method == "ffill":
        return prices.ffill().dropna(how="any")
    raise ValueError("method must be 'drop' or 'ffill'")
