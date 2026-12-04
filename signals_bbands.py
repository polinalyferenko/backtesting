"""
signals_bbands.py
------------------
Bollinger Bands mean-reversion signal: go long when price closes below
the lower band (statistically "too cheap" relative to its recent
average), exit once it closes back above the middle band. Same
hysteresis pattern as the RSI strategy, just driven by price vs. bands
instead of an oscillator.
"""

import pandas as pd


def add_signals(df: pd.DataFrame, window: int = 20, num_std: float = 2.0) -> pd.DataFrame:
    out = df.copy()
    out["BB_mid"] = out["Close"].rolling(window).mean()
    rolling_std = out["Close"].rolling(window).std()
    out["BB_upper"] = out["BB_mid"] + num_std * rolling_std
    out["BB_lower"] = out["BB_mid"] - num_std * rolling_std

    raw_signal = pd.Series(float("nan"), index=out.index)
    raw_signal[out["Close"] < out["BB_lower"]] = 1
    raw_signal[out["Close"] > out["BB_mid"]] = 0
    out["signal"] = raw_signal.ffill().fillna(0)

    out["position"] = out["signal"].shift(1).fillna(0)
    return out
