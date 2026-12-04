"""
pages/3_Bollinger_Bands.py
-----------------------------
Bollinger Bands mean-reversion strategy page.
"""

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from data import fetch_prices
from backtest import backtest_single
from portfolio import build_portfolio_returns
import signals_bbands
from ui_common import render_metrics_table, render_equity_curve, buy_sell_markers

DEFAULT_TICKERS = "AAPL, MSFT, GOOGL"
DEFAULT_BENCHMARK = "^GSPC"


@st.cache_data(show_spinner=False)
def cached_fetch_prices(tickers: tuple, start: str):
    return fetch_prices(list(tickers), start)


def parse_tickers(raw: str):
    return [t.strip().upper() for t in raw.split(",") if t.strip()]


st.title("\U0001F4C9 Bollinger Bands Reversion")
st.caption("Volatility-based reversion: buys when price dips below the lower band, exits near the middle band.")

with st.sidebar:
    st.header("Settings")
    with st.form("bb_settings"):
        tickers_raw = st.text_input("Portfolio tickers (comma-separated)", DEFAULT_TICKERS)
        benchmark_raw = st.text_input("Benchmark ticker", DEFAULT_BENCHMARK)
        start_date = st.date_input("Start date", pd.to_datetime("2015-01-01"))
        window = st.slider("Moving average window (days)", 10, 60, 20)
        num_std = st.slider("Band width (standard deviations)", 1.0, 3.0, 2.0, step=0.25)
        submitted = st.form_submit_button("Run backtest", width="stretch")
    st.caption("Nothing recalculates until you click **Run backtest** above.")

if "bb_result" not in st.session_state:
    st.session_state.bb_result = None

if submitted:
    tickers = parse_tickers(tickers_raw)
    benchmark = benchmark_raw.strip().upper()
    if not tickers:
        st.error("Enter at least one ticker.")
    elif not benchmark:
        st.error("Enter a benchmark ticker.")
    else:
        try:
            with st.spinner("Downloading price data and running the backtest..."):
                prices = cached_fetch_prices(tuple(tickers + [benchmark]), str(start_date))
                backtests = {}
                for t in tickers:
                    df = signals_bbands.add_signals(prices[t], window, num_std)
                    df = backtest_single(df)
                    backtests[t] = df
                portfolio_strategy = build_portfolio_returns(backtests, "strategy_return")
                portfolio_bh = build_portfolio_returns(backtests, "daily_return")
                bench_df = prices[benchmark].copy()
                bench_df["daily_return"] = bench_df["Close"].pct_change()
                st.session_state.bb_result = {
                    "tickers": tickers, "benchmark": benchmark, "backtests": backtests,
                    "portfolio_strategy": portfolio_strategy, "portfolio_bh": portfolio_bh,
                    "bench_df": bench_df,
                }
        except Exception as e:
            st.error(f"Couldn't complete the backtest: {e}")

result = st.session_state.bb_result
if result is None:
    st.info("Set your portfolio in the sidebar and click **Run backtest** to get started.")
else:
    render_metrics_table({
        "Portfolio \u2014 strategy": result["portfolio_strategy"],
        "Portfolio \u2014 buy & hold": result["portfolio_bh"],
        f"Benchmark ({result['benchmark']})": result["bench_df"]["daily_return"],
    })
    render_equity_curve({
        "Strategy": result["portfolio_strategy"],
        "Buy & Hold": result["portfolio_bh"],
        f"Benchmark ({result['benchmark']})": result["bench_df"]["daily_return"],
    })

    st.subheader("Per-ticker signals")
    tabs = st.tabs(result["tickers"])
    for tab, ticker in zip(tabs, result["tickers"]):
        with tab:
            df = result["backtests"][ticker]
            fig, ax = plt.subplots(figsize=(10, 4))
            ax.plot(df.index, df["Close"], label="Close", linewidth=1)
            ax.plot(df.index, df["BB_mid"], label="Middle band", linewidth=1)
            ax.plot(df.index, df["BB_upper"], label="Upper band", linewidth=0.8, linestyle="--")
            ax.plot(df.index, df["BB_lower"], label="Lower band", linewidth=0.8, linestyle="--")
            ax.fill_between(df.index, df["BB_lower"], df["BB_upper"], alpha=0.07)
            buy_sell_markers(ax, df)
            ax.legend(loc="upper left")
            ax.set_title(ticker)
            st.pyplot(fig)
            plt.close(fig)
