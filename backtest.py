"""
backtest.py
-----------
Generic single-ticker backtest. Given a DataFrame with a 'Close' column
and a 'position' column (0 = flat, 1 = fully invested that day), this
computes daily buy-and-hold and strategy returns. It doesn't care which
indicator produced 'position', so every signal-based strategy (MA
crossover, RSI, Bollinger Bands) shares this one function.
"""

import pandas as pd


def backtest_single(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["daily_return"] = out["Close"].pct_change()
    out["strategy_return"] = out["daily_return"] * out["position"]
    return out
