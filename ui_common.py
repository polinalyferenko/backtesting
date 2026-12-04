"""
ui_common.py
------------
Rendering helpers shared by every strategy page, so each page only
has to wire up its own inputs and signal logic -- not reimplement the
metrics table or equity curve chart from scratch.
"""

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from metrics import performance_metrics, METRIC_KEYS


def render_metrics_table(rows: dict):
    """rows: {row_label: daily_return_series}"""
    table = pd.DataFrame({label: performance_metrics(r) for label, r in rows.items()}).T[METRIC_KEYS]
    pct_formats = {c: "{:.2%}" for c in table.columns if c != "Sharpe Ratio"}
    pct_formats["Sharpe Ratio"] = "{:.2f}"
    st.subheader("Performance metrics")
    st.dataframe(table.style.format(pct_formats), width="stretch")


def render_equity_curve(series_dict: dict, title: str = "Growth of $1"):
    """series_dict: {line_label: daily_return_series}"""
    st.subheader(title)
    fig, ax = plt.subplots(figsize=(10, 5))
    for label, returns in series_dict.items():
        (1 + returns.dropna()).cumprod().plot(ax=ax, label=label)
    ax.set_ylabel("Growth of $1")
    ax.set_xlabel("Date")
    ax.legend()
    st.pyplot(fig)
    plt.close(fig)


def buy_sell_markers(ax, df):
    """Scatter buy/sell triangles wherever `signal` flips, on an
    already-created matplotlib axis showing price."""
    buys = df[(df["signal"] == 1) & (df["signal"].shift(1) == 0)]
    sells = df[(df["signal"] == 0) & (df["signal"].shift(1) == 1)]
    ax.scatter(buys.index, buys["Close"], marker="^", color="green", s=60, label="Buy", zorder=5)
    ax.scatter(sells.index, sells["Close"], marker="v", color="red", s=60, label="Sell", zorder=5)
