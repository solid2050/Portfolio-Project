from pathlib import Path
import pandas as pd


def save_csv(obj, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    obj.to_csv(path)


def load_csv(path, index_col=0, parse_dates=True):
    return pd.read_csv(path, index_col=index_col, parse_dates=parse_dates)
