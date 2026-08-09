from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
INTERIM_DIR = DATA_DIR / "interim"
PROCESSED_DIR = DATA_DIR / "processed"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
PHASE1_DIR = OUTPUT_DIR / "phase1_data_collection"
PHASE2_DIR = OUTPUT_DIR / "phase2_data_cleaning"
PHASE3_DIR = OUTPUT_DIR / "phase3_risk_metrics"
TEST_OUTPUT_DIR = OUTPUT_DIR / "tests"

TICKERS = ["AAPL", "MSFT", "NVDA", "JPM", "XOM", "AMZN", "META", "GOOGL", "TSLA", "UNH"]
MARKET_INDEX = "^GSPC"
RISK_FREE_TICKER = "^IRX"
START_DATE = "2020-01-01"
END_DATE = "2025-12-31"
INITIAL_VALUE = 100_000.0
TRADING_DAYS = 252
