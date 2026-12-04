"""
signals_ma.py
-------------
Moving-average crossover signal: long whenever the short-window SMA is
above the long-window SMA, flat otherwise. A trend-following strategy.
"""

import pandas as pd


def add_signals(df: pd.DataFrame, short_window: int = 50, long_window: int = 200) -> pd.DataFrame:
    out = df.copy()
    out["SMA_short"] = out["Close"].rolling(short_window).mean()
    out["SMA_long"] = out["Close"].rolling(long_window).mean()

    out["signal"] = 0
    out.loc[out["SMA_short"] > out["SMA_long"], "signal"] = 1

    # Trade one day after the signal fires, to avoid lookahead bias
    out["position"] = out["signal"].shift(1).fillna(0)
    return out
