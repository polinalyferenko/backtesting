"""
signals_rsi.py
--------------
RSI mean-reversion signal: go long when RSI drops below `lower`
(oversold -- betting on a bounce), and stay long until RSI climbs back
above `upper` (overbought), then go flat. In between those two
thresholds, it just holds whatever position it was already in.
"""

import numpy as np
import pandas as pd


def compute_rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """Classic Wilder-smoothed RSI."""
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    # Wilder's smoothing is just an EMA with alpha = 1/period
    avg_gain = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    rsi = rsi.where(avg_loss != 0, 100)  # no losses in the window at all -> RSI = 100
    return rsi


def add_signals(df: pd.DataFrame, period: int = 14, lower: float = 30, upper: float = 70) -> pd.DataFrame:
    out = df.copy()
    out["RSI"] = compute_rsi(out["Close"], period)

    # Stateful hysteresis, done in a vectorized way: mark the entry/exit
    # points, then forward-fill so the state holds between them.
    raw_signal = pd.Series(np.nan, index=out.index)
    raw_signal[out["RSI"] < lower] = 1
    raw_signal[out["RSI"] > upper] = 0
    out["signal"] = raw_signal.ffill().fillna(0)

    out["position"] = out["signal"].shift(1).fillna(0)
    return out
