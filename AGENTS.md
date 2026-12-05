# AGENTS.md

Context for AI assistants (and humans) working on this repo. Read this first.

## What this project is

Strategy Lab: a Streamlit app that backtests four trading strategies on user-chosen tickers and compares each against equal-weight buy-and-hold and a benchmark (default `^GSPC`). It is a portfolio / resume project, so polish and honesty matter more than feature count.

- Repo: https://github.com/polinalyferenko/backtesting (public, branch `main`)
- Live app: https://backtesting-kyj6h9lrazbptjrlmrerxu.streamlit.app/ (Streamlit Community Cloud; sleeps when idle)
- Run locally: `pip install -r requirements.txt` then `streamlit run Welcome.py`
- Requires: Python 3.9+, `pandas>=2.2` (the `"ME"` resample code), `streamlit>=1.49` (`width="stretch"` on `st.dataframe`, buttons and `st.page_link`)

## Layout

```
Welcome.py                     entry point, four hover cards linking to pages
pages/1_MA_Crossover.py        one Streamlit page per strategy; numeric prefix sets sidebar order
pages/2_RSI_Mean_Reversion.py
pages/3_Bollinger_Bands.py
pages/4_Dual_Momentum_Rotation.py
data.py                        fetch_prices(tickers, start, end=None) -> dict[ticker, DataFrame] via yfinance
backtest.py                    backtest_single(df): adds daily_return and strategy_return
portfolio.py                   build_portfolio_returns(backtests, column): equal-weight mean across tickers
metrics.py                     performance_metrics(returns): Total Return, CAGR, Ann. Volatility, Sharpe, Max Drawdown
ui_common.py                   render_metrics_table, render_equity_curve, buy_sell_markers
signals_ma.py / signals_rsi.py / signals_bbands.py   per-ticker signal modules
momentum.py                    run_rotation(...) for dual momentum
```

## Architecture and conventions

- **Signal strategies (MA, RSI, Bollinger)** share one pipeline: `signals_*.add_signals(df, ...)` -> `backtest_single(df)` -> `build_portfolio_returns(...)`. Each `add_signals` must return the frame with a `signal` column and a `position` column, where `position = signal.shift(1).fillna(0)`. That one-day shift is what prevents lookahead bias. Do not remove it.
- RSI and Bollinger use stateful hysteresis: mark entry (1) and exit (0) points, then `ffill()` and `fillna(0)`.
- **Rotation strategy** does not use `backtest.py` or `portfolio.py`. `run_rotation` returns a dict with keys `strategy_returns`, `buy_hold_returns`, `benchmark_returns`, `holdings`, `weights`. A ticker is held only if it is in the top N by trailing return and that return exceeds `max(0, benchmark trailing return)`. Otherwise cash (0% return). Lookback is `months * 21` trading days; rebalance codes are `"ME"` (monthly) and `"W"` (weekly).
- **Page pattern:** sidebar `st.form` with a "Run backtest" submit button; nothing recalculates until it is clicked. Results are stored in `st.session_state` under `ma_result`, `rsi_result`, `bb_result` and `momentum_result`. Each page defines its own `cached_fetch_prices` (wrapped in `@st.cache_data`) and `parse_tickers`. These are duplicated across pages and could be moved into `ui_common.py` or `data.py`.
- **Metrics:** 252 periods per year, Sharpe uses a 0% risk-free rate. Both are stated in the README.
- Defaults: tickers `AAPL, MSFT, GOOGL` (rotation adds `AMZN`), benchmark `^GSPC`, start date 2015-01-01.
- The yfinance download uses `auto_adjust=True`, and MultiIndex columns are flattened in `data.py`.

## Decisions already made (don't redo without asking)

- **No license file.** The owner chose to add only a `.gitignore`.
- **Streamlit Community Cloud deployment** was done by the owner; the README links to it. Do not suggest deploying again.
- **README voice:** written to the reader ("you"), plain and human, no marketing language. Keep it that way when editing.
- **No invented results.** Never put performance numbers or findings in the README unless the owner ran the app and supplied them.
- Repo description, homepage and topics are already set on GitHub.

## Open items

- Screenshot or GIF of the app in the README (owner needs to supply the image).
- A "Results" / "Findings" section in the README (needs real numbers from the owner's runs).
- No tests. Candidates: `metrics.py` against a known return series, and signal modules checking that `position` never uses same-day information.
- Optional cleanup: de-duplicate `cached_fetch_prices` and `parse_tickers` across pages.
- Possible extensions listed in the README: a "compare all four" page, a larger rotation universe such as sector ETFs, and transaction costs and slippage.

## Working notes for assistants

- Always read the existing file before editing it. The README, `requirements.txt` and `data.py` were edited after the first push.
- Commits are made through the GitHub connector (Composio), usually as one commit per logical change.
- The sandbox used for earlier work could not reach Yahoo Finance, so the app has not been run end to end by an assistant. Only the Streamlit `width="stretch"` minimum version was verified, by installing versions and calling the widgets. Do not claim the app works without evidence from the owner.
- This is educational software, not investment advice. Keep that disclaimer in the README.
