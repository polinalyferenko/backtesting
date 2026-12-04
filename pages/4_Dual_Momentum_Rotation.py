"""
pages/4_Dual_Momentum_Rotation.py
-------------------------------------
Dual Momentum Rotation strategy page. Different shape than the other
three pages: there's no per-ticker signal, so instead of per-ticker
tabs it shows a chart and table of what was held, and when.
"""

import pandas as pd
import streamlit as st

from data import fetch_prices
import momentum
from ui_common import render_metrics_table, render_equity_curve

DEFAULT_TICKERS = "AAPL, MSFT, GOOGL, AMZN"
DEFAULT_BENCHMARK = "^GSPC"


@st.cache_data(show_spinner=False)
def cached_fetch_prices(tickers: tuple, start: str):
    return fetch_prices(list(tickers), start)


def parse_tickers(raw: str):
    return [t.strip().upper() for t in raw.split(",") if t.strip()]


st.title("\U0001F504 Dual Momentum Rotation")
st.caption(
    "Cross-sectional rotation: periodically holds only the tickers with the strongest "
    "trailing returns, and only if they're also beating the benchmark. Everything else "
    "sits in cash."
)

with st.sidebar:
    st.header("Settings")
    with st.form("momentum_settings"):
        tickers_raw = st.text_input("Rotation universe (comma-separated)", DEFAULT_TICKERS)
        benchmark_raw = st.text_input("Benchmark ticker", DEFAULT_BENCHMARK)
        start_date = st.date_input("Start date", pd.to_datetime("2015-01-01"))
        lookback_months = st.slider("Momentum lookback (months)", 1, 12, 6)
        top_n = st.slider("How many tickers to hold at once", 1, 5, 1)
        rebalance_label = st.selectbox("Rebalance frequency", ["Monthly", "Weekly"])
        submitted = st.form_submit_button("Run backtest", width="stretch")
    st.caption("Nothing recalculates until you click **Run backtest** above.")

if "momentum_result" not in st.session_state:
    st.session_state.momentum_result = None

if submitted:
    tickers = parse_tickers(tickers_raw)
    benchmark = benchmark_raw.strip().upper()
    rebalance_code = "ME" if rebalance_label == "Monthly" else "W"

    if len(tickers) < 2:
        st.error("Enter at least two tickers so there's something to rotate between.")
    elif not benchmark:
        st.error("Enter a benchmark ticker.")
    else:
        effective_top_n = min(top_n, len(tickers))
        if effective_top_n < top_n:
            st.warning(f"Only {len(tickers)} tickers entered \u2014 holding at most {effective_top_n} at once.")
        try:
            with st.spinner("Downloading price data and running the backtest..."):
                prices = cached_fetch_prices(tuple(tickers + [benchmark]), str(start_date))
                result = momentum.run_rotation(
                    prices, tickers, benchmark,
                    lookback_days=lookback_months * 21,
                    top_n=effective_top_n,
                    rebalance=rebalance_code,
                )
                st.session_state.momentum_result = {**result, "tickers": tickers, "benchmark": benchmark}
        except Exception as e:
            st.error(f"Couldn't complete the backtest: {e}")

result = st.session_state.momentum_result
if result is None:
    st.info("Set your rotation universe in the sidebar and click **Run backtest** to get started.")
else:
    render_metrics_table({
        "Rotation strategy": result["strategy_returns"],
        "Equal-weight buy & hold": result["buy_hold_returns"],
        f"Benchmark ({result['benchmark']})": result["benchmark_returns"],
    })
    render_equity_curve({
        "Rotation strategy": result["strategy_returns"],
        "Equal-weight buy & hold": result["buy_hold_returns"],
        f"Benchmark ({result['benchmark']})": result["benchmark_returns"],
    })

    st.subheader("What was held, and when")
    st.area_chart(result["weights"])
    st.dataframe(result["holdings"], width="stretch")
