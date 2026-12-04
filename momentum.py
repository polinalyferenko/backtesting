"""
momentum.py
-----------
Dual-momentum rotation. On a fixed schedule (e.g. monthly), rank the
portfolio's tickers by trailing return and hold only the strongest
ones -- and only if they're ALSO beating the benchmark and have
positive momentum (that "and" is the "dual" part: relative momentum
AND absolute momentum). Anything that doesn't qualify sits in cash
(0% return) for that period instead.

This is a different shape of strategy than the other three: instead
of an independent long/flat signal per ticker, it picks a subset of
the whole basket at each rebalance date.
"""

import numpy as np
import pandas as pd


def _trailing_return(close: pd.Series, lookback_days: int) -> float:
    close = close.dropna()
    if len(close) <= lookback_days:
        return np.nan
    return close.iloc[-1] / close.iloc[-1 - lookback_days] - 1


def run_rotation(prices: dict, tickers: list, benchmark: str,
                  lookback_days: int = 126, top_n: int = 1, rebalance: str = "ME") -> dict:
    """
    Parameters
    ----------
    prices : dict[str, pandas.DataFrame]
        Output of data.fetch_prices -- must include every ticker in
        `tickers` plus the benchmark.
    tickers : list[str]
        The rotation universe (does not include the benchmark).
    benchmark : str
        Ticker used as the "beat this or sit in cash" hurdle.
    lookback_days : int
        Trading days of trailing return used to rank momentum.
    top_n : int
        How many tickers to hold at once (equally weighted).
    rebalance : str
        Pandas resample code, e.g. "ME" (month-end) or "W" (weekly).

    Returns
    -------
    dict with:
        strategy_returns : daily returns of the rotation strategy
        buy_hold_returns  : daily returns of an equal-weight buy & hold
                             of the same ticker universe, for comparison
        benchmark_returns : daily returns of the benchmark alone
        holdings          : DataFrame, one row per rebalance date,
                             showing what was held for that period
        weights           : DataFrame (date x ticker) of daily weights,
                             handy for an area chart of holdings over time
    """
    closes = pd.concat({t: prices[t]["Close"] for t in tickers + [benchmark]}, axis=1)
    closes = closes.sort_index()
    daily_returns = closes.pct_change()

    rebalance_dates = closes.resample(rebalance).last().index
    rebalance_dates = rebalance_dates[rebalance_dates <= closes.index[-1]]

    strategy_returns = pd.Series(0.0, index=closes.index)
    weights = pd.DataFrame(0.0, index=closes.index, columns=tickers)
    holdings_log = []

    for i, reb_date in enumerate(rebalance_dates):
        period_end = rebalance_dates[i + 1] if i + 1 < len(rebalance_dates) else closes.index[-1]
        window = closes.loc[:reb_date]

        if len(window) <= lookback_days:
            holdings_log.append({"date": reb_date, "holdings": "CASH (warming up)"})
            continue

        momentum = {t: _trailing_return(window[t], lookback_days) for t in tickers}
        bench_momentum = _trailing_return(window[benchmark], lookback_days)
        hurdle = max(0.0, bench_momentum) if bench_momentum == bench_momentum else 0.0

        ranked = sorted(
            ((t, m) for t, m in momentum.items() if m == m),  # drop NaNs
            key=lambda kv: kv[1], reverse=True,
        )
        qualifiers = [t for t, m in ranked[:top_n] if m > hurdle]

        holdings_log.append({"date": reb_date, "holdings": ", ".join(qualifiers) if qualifiers else "CASH"})

        period_mask = (closes.index > reb_date) & (closes.index <= period_end)
        if qualifiers:
            weight = 1 / len(qualifiers)
            strategy_returns.loc[period_mask] = daily_returns.loc[period_mask, qualifiers].sum(axis=1) * weight
            weights.loc[period_mask, qualifiers] = weight
        # else: stays 0.0 (cash) for that period, already initialized

    buy_hold_returns = daily_returns[tickers].mean(axis=1, skipna=True)
    benchmark_returns = daily_returns[benchmark]
    holdings_df = pd.DataFrame(holdings_log).set_index("date")

    return {
        "strategy_returns": strategy_returns,
        "buy_hold_returns": buy_hold_returns,
        "benchmark_returns": benchmark_returns,
        "holdings": holdings_df,
        "weights": weights,
    }
