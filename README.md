# Strategy Lab: a 4-strategy backtesting site

An interactive Streamlit site that backtests four different trading
strategies against the same kind of portfolio-performance metrics
(CAGR, volatility, Sharpe ratio, max drawdown) and benchmarks each one
against buy-and-hold and the S&P 500. Built to show range: two
trend-following approaches and two mean-reversion approaches, plus one
that rotates between tickers entirely.

## The four strategies

| Strategy | Style | Idea |
|---|---|---|
| **MA Crossover** | Trend-following | Long when the short moving average is above the long moving average |
| **RSI Mean-Reversion** | Counter-trend | Long when RSI is oversold (<30), exits once overbought (>70) |
| **Bollinger Bands** | Volatility-based reversion | Long when price dips below the lower band, exits near the middle band |
| **Dual Momentum Rotation** | Cross-sectional rotation | Holds only the tickers with the strongest trailing return, and only if they're beating the benchmark too |

## Setup

```bash
pip install -r requirements.txt
streamlit run Welcome.py
```

Requires Python 3.9+.

This opens the welcome page, where four cards -- one per strategy --
expand on hover to explain how each one works. Click a card (or use
the sidebar) to open that strategy's page. Every page has its own
settings form in the sidebar (tickers, benchmark, start date, and
that strategy's parameters); nothing recalculates until you click
**Run backtest**, so you can line up all your changes first.

## Project structure

```
Welcome.py                    <- entry point + welcome page (hover cards)
pages/
  1_MA_Crossover.py
  2_RSI_Mean_Reversion.py
  3_Bollinger_Bands.py
  4_Dual_Momentum_Rotation.py
data.py                       <- fetches prices via yfinance
backtest.py                   <- generic single-ticker backtest (shared)
portfolio.py                  <- equal-weight combiner (shared)
metrics.py                    <- CAGR / vol / Sharpe / drawdown (shared)
ui_common.py                  <- shared metrics table + equity curve rendering
signals_ma.py                 <- MA crossover signal
signals_rsi.py                <- RSI signal (+ the RSI calculation itself)
signals_bbands.py             <- Bollinger Bands signal
momentum.py                   <- rotation logic (ranking, rebalancing, weights)
```

The three signal-based strategies (MA, RSI, Bollinger) all share the
same `backtest.py` and `portfolio.py` -- each one just needs to
produce a `position` column (long/flat), and the backtest math is
identical regardless of which indicator produced it. The momentum
rotation strategy is structured differently on purpose: it doesn't
trade each ticker independently, so it has its own module.

## Streamlit navigation, if you're curious

This uses Streamlit's classic `pages/` folder convention: any `.py`
file in `pages/` automatically becomes a page in the left sidebar,
ordered by the leading number in its filename. `st.page_link(...)` on
the welcome page then links each card straight to its page. (Streamlit
also has a newer `st.navigation`/`st.Page` API, but it requires
`page_link` calls to reference the actual `Page` objects rather than
plain file paths -- the `pages/` folder approach used here is simpler
for a project this size.)

## Ideas for extending this further

- Add a fifth "Compare all four" page that overlays every strategy's
  equity curve on one chart.
- Let the momentum rotation strategy pick from a larger universe
  (e.g. all S&P 500 sector ETFs) instead of individual stocks.
- Account for transaction costs and slippage -- all four strategies
  currently assume free, instant trades.
- Deploy it on [Streamlit Community Cloud](https://streamlit.io/cloud)
  so you have a live link to share, not just code.

## Note

This is an educational backtesting project, not investment advice. It
doesn't account for trading costs, taxes, or slippage, so real-world
results would be worse than what's shown here.
