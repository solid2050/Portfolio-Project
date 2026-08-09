from datetime import date, timedelta

import pandas as pd
import streamlit as st

from src.config.settings import END_DATE, INITIAL_VALUE, START_DATE, TICKERS
from src.main import run_pipeline


st.set_page_config(
    page_title="Portfolio Risk Dashboard",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Portfolio Data and Risk Dashboard")
st.caption("Interactive interface for the three-phase portfolio pipeline")

with st.sidebar:
    st.header("Pipeline settings")

    selected_tickers = st.multiselect(
        "Portfolio tickers",
        options=TICKERS,
        default=TICKERS,
        help="Select the assets included in the equal-weighted portfolio.",
    )

    start_date = st.date_input(
        "Start date",
        value=pd.Timestamp(START_DATE).date(),
    )

    default_end = pd.Timestamp(END_DATE).date()
    if default_end > date.today():
        default_end = date.today() - timedelta(days=1)

    end_date = st.date_input(
        "End date",
        value=default_end,
    )

    initial_value = st.number_input(
        "Initial portfolio value",
        min_value=1.0,
        value=float(INITIAL_VALUE),
        step=1000.0,
    )

    winsorize = st.checkbox(
        "Winsorize extreme returns",
        value=False,
        help="Clip extreme returns at the 1st and 99th percentiles.",
    )

    run_button = st.button(
        "Run pipeline",
        type="primary",
        use_container_width=True,
    )

if not selected_tickers:
    st.warning("Select at least one ticker.")
    st.stop()

if start_date >= end_date:
    st.error("The start date must be earlier than the end date.")
    st.stop()

if run_button:
    with st.spinner("Downloading, cleaning, and analyzing market data..."):
        try:
            results = run_pipeline(
                start=start_date.isoformat(),
                end=end_date.isoformat(),
                tickers=selected_tickers,
                initial_value=initial_value,
                winsorize=winsorize,
            )
            st.session_state["results"] = results
            st.session_state["run_description"] = (
                f"{start_date} to {end_date} | "
                f"{len(selected_tickers)} assets"
            )
            st.success("Pipeline completed successfully.")
        except Exception as error:
            st.session_state.pop("results", None)
            st.error(f"Pipeline failed: {error}")
            st.exception(error)

if "results" not in st.session_state:
    st.info("Configure the portfolio in the sidebar and click 'Run pipeline'.")
    st.stop()

results = st.session_state["results"]
st.caption(st.session_state.get("run_description", ""))

portfolio_value = results["portfolio_value"].dropna()
portfolio_returns = results["portfolio_returns"].dropna()
volatility = results["rolling_volatility"].dropna()
daily_pnl = results["daily_pnl"].dropna()

latest_value = float(portfolio_value.iloc[-1])
total_return = latest_value / initial_value - 1
latest_volatility = float(volatility.iloc[-1]) if not volatility.empty else float("nan")
worst_daily_return = float(portfolio_returns.min())

col1, col2, col3, col4 = st.columns(4)
col1.metric("Latest portfolio value", f"${latest_value:,.2f}")
col2.metric("Total return", f"{total_return:.2%}")
col3.metric(
    "Rolling volatility",
    "N/A" if pd.isna(latest_volatility) else f"{latest_volatility:.2%}",
)
col4.metric("Worst daily return", f"{worst_daily_return:.2%}")

price_tab, return_tab, risk_tab, data_tab = st.tabs(
    ["Portfolio value", "Returns", "Risk metrics", "Data"]
)

with price_tab:
    st.subheader("Portfolio value")
    st.line_chart(portfolio_value)

    st.subheader("Daily P&L")
    st.bar_chart(daily_pnl)

with return_tab:
    st.subheader("Portfolio returns")
    st.line_chart(portfolio_returns)

    st.subheader("Asset log returns")
    st.line_chart(results["returns_clean"])

with risk_tab:
    st.subheader("Rolling annualized volatility")
    st.line_chart(volatility)

    st.subheader("Risk summary")
    risk_summary = pd.DataFrame(
        {
            "metric": [
                "Historical 95% VaR",
                "Latest rolling volatility",
                "Worst daily return",
                "Average daily return",
            ],
            "value": [
                abs(float(portfolio_returns.quantile(0.05) * initial_value)),
                latest_volatility,
                worst_daily_return,
                float(portfolio_returns.mean()),
            ],
        }
    )
    st.dataframe(risk_summary, use_container_width=True, hide_index=True)

with data_tab:
    st.subheader("Clean price matrix")
    st.dataframe(results["prices_clean"].tail(20), use_container_width=True)

    st.subheader("Portfolio return series")
    st.dataframe(
        portfolio_returns.to_frame().tail(20),
        use_container_width=True,
    )

    st.download_button(
        "Download clean prices",
        data=results["prices_clean"].to_csv().encode("utf-8"),
        file_name="clean_prices.csv",
        mime="text/csv",
    )

    st.download_button(
        "Download portfolio returns",
        data=portfolio_returns.to_frame().to_csv().encode("utf-8"),
        file_name="portfolio_returns.csv",
        mime="text/csv",
    )