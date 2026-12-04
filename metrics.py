"""
metrics.py
----------
Portfolio-style performance metrics for a daily return series.
Shared by every strategy page.
"""

import numpy as np
import pandas as pd

METRIC_KEYS = ["Total Return", "CAGR", "Ann. Volatility", "Sharpe Ratio", "Max Drawdown"]


def performance_metrics(returns: pd.Series, periods_per_year: int = 252) -> dict:
    """
    Total return, CAGR, annualized volatility, Sharpe ratio (0% risk-free
    rate, for simplicity), and max drawdown.
    """
    returns = returns.dropna()
    if returns.empty:
        return {k: np.nan for k in METRIC_KEYS}

    cumulative = (1 + returns).cumprod()
    n_years = len(returns) / periods_per_year

    total_return = cumulative.iloc[-1] - 1
    cagr = cumulative.iloc[-1] ** (1 / n_years) - 1 if n_years > 0 else np.nan
    ann_vol = returns.std() * np.sqrt(periods_per_year)
    sharpe = (returns.mean() * periods_per_year) / ann_vol if ann_vol else np.nan

    running_max = cumulative.cummax()
    drawdown = (cumulative - running_max) / running_max
    max_dd = drawdown.min()

    return {
        "Total Return": total_return,
        "CAGR": cagr,
        "Ann. Volatility": ann_vol,
        "Sharpe Ratio": sharpe,
        "Max Drawdown": max_dd,
    }


def print_metrics(name: str, metrics: dict):
    print(f"\n--- {name} ---")
    for k in METRIC_KEYS:
        v = metrics.get(k, np.nan)
        if pd.isna(v):
            print(f"{k:>18}: n/a")
        elif k == "Sharpe Ratio":
            print(f"{k:>18}: {v:.2f}")
        else:
            print(f"{k:>18}: {v:.2%}")
