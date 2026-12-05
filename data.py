"""
data.py
-------
Handles fetching historical price data from Yahoo Finance via yfinance.
Shared by every strategy page.
"""

import pandas as pd
import streamlit as st
import yfinance as yf

# Cache limits. Without these, every distinct (tickers, start date) combination
# a visitor tries is kept in memory forever, and prices never refresh.
CACHE_TTL_SECONDS = 6 * 60 * 60   # re-download after 6 hours
CACHE_MAX_ENTRIES = 16            # evict the least recently used beyond this


def fetch_prices(tickers, start, end=None):
    """
    Download adjusted daily close prices for a list of tickers.

    Parameters
    ----------
    tickers : list[str]
        Ticker symbols to download, e.g. ["AAPL", "MSFT"].
    start : str
        Start date as "YYYY-MM-DD".
    end : str, optional
        End date as "YYYY-MM-DD". Defaults to today if omitted.

    Returns
    -------
    dict[str, pandas.DataFrame]
        One DataFrame per ticker, each with (at least) a 'Close' column
        that is already split/dividend adjusted.
    """
    data = {}
    for ticker in tickers:
        df = yf.download(ticker, start=start, end=end, auto_adjust=True, progress=False)
        if df.empty:
            raise ValueError(
                f"No data returned for '{ticker}'. Check the ticker symbol or date range."
            )
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        data[ticker] = df
    return data


@st.cache_data(ttl=CACHE_TTL_SECONDS, max_entries=CACHE_MAX_ENTRIES, show_spinner=False)
def cached_fetch_prices(tickers: tuple, start: str):
    """Cached wrapper used by every strategy page. `tickers` must be a tuple so it can be hashed."""
    return fetch_prices(list(tickers), start)
