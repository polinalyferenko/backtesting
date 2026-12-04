"""
portfolio.py
------------
Combines several tickers' return series into one equal-weighted
portfolio. Used by the three per-ticker-signal strategies (MA
crossover, RSI, Bollinger Bands). The momentum rotation strategy
builds its own weighting since it picks a subset of tickers at each
rebalance rather than trading every ticker every day.
"""

import pandas as pd


def build_portfolio_returns(backtests: dict, column: str) -> pd.Series:
    """
    Equal-weight several tickers' daily return series (e.g.
    'strategy_return' or 'daily_return') into one portfolio-level
    daily return series.
    """
    returns = pd.concat(
        {ticker: df[column] for ticker, df in backtests.items()}, axis=1
    )
    return returns.mean(axis=1, skipna=True)
