import yfinance as yf


def validate_tickers(tickers):
    valid, invalid = [], []
    for ticker in dict.fromkeys(tickers):
        try:
            history = yf.Ticker(ticker).history(period="5d", auto_adjust=False)
            (valid if not history.empty else invalid).append(ticker)
        except Exception:
            invalid.append(ticker)
    return {"valid": valid, "invalid": invalid}
