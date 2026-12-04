"""
pages/2_RSI_Mean_Reversion.py
--------------------------------
RSI Mean-Reversion strategy page.
"""

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from data import fetch_prices
from backtest import backtest_single
from portfolio import build_portfolio_returns
import signals_rsi
from ui_common import render_metrics_table, render_equity_curve, buy_sell_markers

DEFAULT_TICKERS = "AAPL, MSFT, GOOGL"
DEFAULT_BENCHMARK = "^GSPC"


@st.cache_data(show_spinner=False)
def cached_fetch_prices(tickers: tuple, start: str):
    return fetch_prices(list(tickers), start)


def parse_tickers(raw: str):
    return [t.strip().upper() for t in raw.split(",") if t.strip()]


st.title("\U0001F501 RSI Mean-Reversion")
st.caption("Counter-trend: buys when RSI is oversold, exits once it's overbought again.")

with st.sidebar:
    st.header("Settings")
    with st.form("rsi_settings"):
        tickers_raw = st.text_input("Portfolio tickers (comma-separated)", DEFAULT_TICKERS)
        benchmark_raw = st.text_input("Benchmark ticker", DEFAULT_BENCHMARK)
        start_date = st.date_input("Start date", pd.to_datetime("2015-01-01"))
        period = st.slider("RSI period (days)", 5, 30, 14)
        lower = st.slider("Oversold threshold (buy below)", 10, 40, 30)
        upper = st.slider("Overbought threshold (sell above)", 60, 90, 70)
        submitted = st.form_submit_button("Run backtest", width="stretch")
    st.caption("Nothing recalculates until you click **Run backtest** above.")

if "rsi_result" not in st.session_state:
    st.session_state.rsi_result = None

if submitted:
    tickers = parse_tickers(tickers_raw)
    benchmark = benchmark_raw.strip().upper()
    if not tickers:
        st.error("Enter at least one ticker.")
    elif not benchmark:
        st.error("Enter a benchmark ticker.")
    elif lower >= upper:
        st.error("The oversold threshold must be lower than the overbought threshold.")
    else:
        try:
            with st.spinner("Downloading price data and running the backtest..."):
                prices = cached_fetch_prices(tuple(tickers + [benchmark]), str(start_date))
                backtests = {}
                for t in tickers:
                    df = signals_rsi.add_signals(prices[t], period, lower, upper)
                    df = backtest_single(df)
                    backtests[t] = df
                portfolio_strategy = build_portfolio_returns(backtests, "strategy_return")
                portfolio_bh = build_portfolio_returns(backtests, "daily_return")
                bench_df = prices[benchmark].copy()
                bench_df["daily_return"] = bench_df["Close"].pct_change()
                st.session_state.rsi_result = {
                    "tickers": tickers, "benchmark": benchmark, "backtests": backtests,
                    "portfolio_strategy": portfolio_strategy, "portfolio_bh": portfolio_bh,
                    "bench_df": bench_df, "lower": lower, "upper": upper,
                }
        except Exception as e:
            st.error(f"Couldn't complete the backtest: {e}")

result = st.session_state.rsi_result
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
            fig, (ax_price, ax_rsi) = plt.subplots(
                2, 1, figsize=(10, 6), sharex=True, gridspec_kw={"height_ratios": [2, 1]}
            )
            ax_price.plot(df.index, df["Close"], label="Close", linewidth=1)
            buy_sell_markers(ax_price, df)
            ax_price.legend(loc="upper left")
            ax_price.set_title(ticker)

            ax_rsi.plot(df.index, df["RSI"], color="purple", linewidth=1, label="RSI")
            ax_rsi.axhline(result["upper"], color="red", linestyle="--", linewidth=0.8)
            ax_rsi.axhline(result["lower"], color="green", linestyle="--", linewidth=0.8)
            ax_rsi.set_ylim(0, 100)
            ax_rsi.set_ylabel("RSI")
            ax_rsi.legend(loc="upper left")

            st.pyplot(fig)
            plt.close(fig)
