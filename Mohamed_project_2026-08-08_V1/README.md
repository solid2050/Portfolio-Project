# Portfolio Data and Risk Pipeline

A modular Python project for collecting financial market data, cleaning prices and returns, constructing an equal-weighted portfolio, and calculating portfolio risk metrics.

The project is organized into separate modules so that data collection, data cleaning, portfolio analysis, and risk modeling can be developed and tested independently.

## Project objectives

This pipeline implements the following workflow:

1. Collect daily adjusted close prices.
2. Validate ticker symbols.
3. Collect a market-index price series.
4. Build portfolio weights.
5. Align trading dates across assets.
6. Handle missing and stale prices.
7. Calculate logarithmic returns.
8. Calculate weighted portfolio returns.
9. Calculate rolling annualized volatility.
10. Calculate historical Value at Risk.
11. Calculate daily portfolio value and daily P&L.
12. Run unit tests for the main components.

## Project structure

```text
project/
├── src/
│   ├── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py
│   ├── data_collection/
│   │   ├── __init__.py
│   │   ├── download_prices.py
│   │   ├── validate_tickers.py
│   │   └── build_portfolio.py
│   ├── data_cleaning/
│   │   ├── __init__.py
│   │   ├── cleaning.py
│   │   ├── missing_data.py
│   │   ├── outliers.py
│   │   └── returns.py
│   ├── risk_model/
│   │   ├── __init__.py
│   │   ├── volatility.py
│   │   ├── var_model.py
│   │   └── stress_testing.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── logger.py
│   │   ├── io_helpers.py
│   │   └── validators.py
│   └── main.py
├── data/
│   ├── raw/
│   ├── interim/
│   └── processed/
├── outputs/
│   ├── phase1_data_collection/
│   ├── phase2_data_cleaning/
│   ├── phase3_risk_metrics/
│   └── tests/
├── tests/
│   ├── test_data_collection.py
│   ├── test_data_cleaning.py
│   └── test_risk_model.py
├── notebooks/
├── requirements.txt
├── README.md
└── .gitignore
```

## Data source

The current implementation uses Yahoo Finance through the `yfinance` Python package. It downloads daily adjusted close prices and a market-index series. Internet access is required when running the data-collection stage.

The default market universe is:

```python
[
    "AAPL", "MSFT", "NVDA", "JPM", "XOM",
    "AMZN", "META", "GOOGL", "TSLA", "UNH"
]
```

The default market index is:

```text
^GSPC
```

## Installation

### 1. Create the environment

From the project root:

```bash
python -m venv .venv
```

### 2. Activate the environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Windows Command Prompt:

```cmd
.venv\Scripts\activate
```

macOS or Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Running the pipeline

Run the pipeline with the default settings:

```bash
python -m src.main
```

The default configuration is defined in `src/config/settings.py`.

### Custom dates

```bash
python -m src.main \
    --start 2020-01-01 \
    --end 2025-12-31
```

### Custom ticker universe

```bash
python -m src.main \
    --start 2020-01-01 \
    --end 2025-12-31 \
    --tickers AAPL MSFT NVDA JPM XOM
```

### Custom initial portfolio value

```bash
python -m src.main \
    --initial-value 250000
```

### Winsorize extreme returns

Winsorization is optional and should only be enabled after checking whether extreme returns are data errors or genuine market movements.

```bash
python -m src.main \
    --start 2020-01-01 \
    --end 2025-12-31 \
    --winsorize
```

## Pipeline phases

### Phase 1: Data collection

The data-collection modules perform the following tasks:

- Validate ticker symbols.
- Download adjusted close prices.
- Download market-index prices.
- Create equal portfolio weights.
- Save raw data.

Raw outputs are saved to:

```text
data/raw/adjusted_prices.csv
data/raw/market_index.csv
```

### Phase 2: Data cleaning

The data-cleaning modules perform the following tasks:

- Sort observations by trading date.
- Remove rows containing only missing values.
- Align assets on common trading dates.
- Remove incomplete rows.
- Remove stale prices after a configurable number of unchanged observations.
- Calculate logarithmic returns.
- Optionally winsorize extreme return values.
- Calculate weighted portfolio returns.

The main calculations are:

\[
r_{i,t} = \ln\left(\frac{P_{i,t}}{P_{i,t-1}}\right)
\]

and:

\[
r_{p,t} = \sum_{i=1}^{N} w_i r_{i,t}
\]

Phase 2 outputs are saved to:

```text
outputs/phase2_data_cleaning/clean_prices.csv
outputs/phase2_data_cleaning/log_returns.csv
outputs/phase2_data_cleaning/portfolio_returns.csv
```

### Phase 3: Risk metrics

The risk-model modules calculate:

- Rolling annualized volatility.
- Historical Value at Risk.
- Parametric Value at Risk.
- Portfolio stress values.
- Daily portfolio value.
- Daily portfolio P&L.
- Daily portfolio returns.

Rolling annualized volatility is calculated as:

\[
\sigma_{annualized} = \sigma_{daily} \sqrt{252}
\]

Historical VaR is estimated from the lower tail of the portfolio-return distribution.

Phase 3 outputs are saved to:

```text
outputs/phase3_risk_metrics/rolling_volatility.csv
outputs/phase3_risk_metrics/portfolio_value.csv
outputs/phase3_risk_metrics/daily_pnl.csv
outputs/phase3_risk_metrics/daily_returns.csv
outputs/phase3_risk_metrics/var_metrics.csv
```

## Running tests

Run the complete test suite:

```bash
pytest -v
```

Run a specific test file:

```bash
pytest tests/test_data_collection.py -v
pytest tests/test_data_cleaning.py -v
pytest tests/test_risk_model.py -v
```

Run a specific test function:

```bash
pytest tests/test_data_cleaning.py::test_log_returns -v
```

The tests use synthetic data for most calculations and therefore do not require internet access.

## Example Python usage

The pipeline can also be called from another Python module:

```python
from src.main import run_pipeline

results = run_pipeline(
    start="2020-01-01",
    end="2025-12-31",
    tickers=["AAPL", "MSFT", "NVDA"],
    initial_value=100_000,
)

print(results["portfolio_value"].tail())
print(results["rolling_volatility"].tail())
```

## Important assumptions

- Prices are downloaded using adjusted close values.
- The default portfolio is equal-weighted.
- The volatility annualization factor is 252 trading days.
- Missing dates are aligned using an inner-style intersection of available trading dates.
- The current command-line pipeline calculates portfolio value from weighted portfolio returns.
- Historical market-cap weights are not currently implemented.
- Risk-free-rate data is not currently included in the main pipeline.
- Transaction costs, bid-ask spreads, taxes, and slippage are not modeled.

## Extensions

Possible next improvements include:

- User-defined portfolio weights from a configuration file.
- Monthly, quarterly, or annual portfolio rebalancing.
- Historical market-cap-weighted portfolios.
- Long-short portfolio construction.
- Risk-free-rate integration and excess-return calculations.
- Conditional VaR or Expected Shortfall.
- GARCH volatility models.
- Parametric and Monte Carlo stress testing.
- Database storage using SQLite, DuckDB, or PostgreSQL.
- Data-source fallback using Stooq, Alpha Vantage, Polygon, or WRDS.
- Notebook-based exploratory data analysis.

## Troubleshooting

### `ModuleNotFoundError: No module named 'src'`

Run the project from the project root:

```bash
python -m src.main
```

Also confirm that `src/__init__.py` exists.

### `No price data returned`

Check the ticker symbols, date range, internet connection, and Yahoo Finance availability.

### Invalid ticker error

Run the validation code separately or test the ticker on Yahoo Finance. A ticker may be unavailable, delisted, misspelled, or formatted differently.

### Missing-value errors

Inspect the raw file under `data/raw/` before changing the missing-value policy. The cleaning module currently removes rows that do not contain observations for every asset.

## License

This project is intended for educational and research purposes. It is not investment advice and should not be used as the sole basis for trading or investment decisions.
