"""
data.py
-------
Handles fetching historical price data from Yahoo Finance via yfinance.
Shared by every strategy page.
"""

import pandas as pd
import yfinance as yf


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
