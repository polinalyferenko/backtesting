# Strategy Lab

**[Try it live](https://backtesting-kyj6h9lrazbptjrlmrerxu.streamlit.app/)**, no install needed.

A small Streamlit app for backtesting four trading strategies on stocks you choose. Pick your tickers, a start date and the strategy's settings, click **Run backtest**, and see how it would have done compared with simply buying and holding, and with a benchmark (the S&P 500 by default).

The four strategies are deliberately different from each other, so you can see how each style behaves on the same stocks:

| Strategy | Style | The idea |
|---|---|---|
| **MA Crossover** | Trend-following | Be invested while the short moving average is above the long one |
| **RSI Mean-Reversion** | Counter-trend | Buy when RSI says oversold (below 30), sell once it says overbought (above 70) |
| **Bollinger Bands** | Volatility-based reversion | Buy when price drops below the lower band, sell once it recovers past the middle band |
| **Dual Momentum Rotation** | Cross-sectional rotation | Hold only the strongest recent performers, and only if they're also beating the benchmark. Otherwise sit in cash |

## Run it yourself

The [live version](https://backtesting-kyj6h9lrazbptjrlmrerxu.streamlit.app/) is the quickest way in. If you'd rather run it locally, you'll need Python 3.9 or newer and an internet connection (prices come from Yahoo Finance).

```bash
git clone https://github.com/polinalyferenko/backtesting.git
cd backtesting
pip install -r requirements.txt
streamlit run Welcome.py
```

That opens a welcome page with one card per strategy. Hover over a card to see how the strategy works, then click through to try it. You can also jump between strategies from the sidebar.

Every strategy page keeps its settings in the sidebar: tickers, benchmark, start date, plus whatever that strategy needs (window lengths, thresholds, lookback). Nothing recalculates until you click **Run backtest**, so you can adjust as many settings as you like first.

## What you get on each page

- **A metrics table** with total return, CAGR, annualized volatility, Sharpe ratio and max drawdown for the strategy, for buy-and-hold, and for your benchmark.
- **A growth-of-$1 chart** that puts all three on the same axes.
- **Per-ticker charts** for the three signal-based strategies, with buy and sell markers on the price line, so you can check where and why trades happened.
- **A holdings view** for the rotation strategy: an area chart and a table of what you'd have held after each rebalance.

## How the code is organized

```
Welcome.py                    <- entry point + welcome page (hover cards)
pages/
  1_MA_Crossover.py
  2_RSI_Mean_Reversion.py
  3_Bollinger_Bands.py
  4_Dual_Momentum_Rotation.py
data.py                       <- fetches prices via yfinance
backtest.py                   <- single-ticker backtest (shared)
portfolio.py                  <- equal-weight combiner (shared)
metrics.py                    <- CAGR / volatility / Sharpe / drawdown (shared)
ui_common.py                  <- shared metrics table + equity curve rendering
signals_ma.py                 <- MA crossover signal
signals_rsi.py                <- RSI signal (and the RSI calculation itself)
signals_bbands.py             <- Bollinger Bands signal
momentum.py                   <- rotation logic (ranking, rebalancing, weights)
```

The MA, RSI and Bollinger strategies all follow the same pattern. Each signal file turns prices into a `position` column (0 = out, 1 = in), and the shared `backtest.py` and `portfolio.py` do the rest. Adding a fifth strategy of this kind mostly means writing one new signal file and one new page.

The rotation strategy doesn't fit that pattern. It chooses a subset of your tickers at each rebalance instead of trading every ticker every day, so it has its own module, `momentum.py`.

For navigation, the app uses Streamlit's `pages/` folder convention: any `.py` file in that folder becomes a sidebar page, ordered by the number at the start of its filename, and the welcome cards link to them with `st.page_link`.

## Good to know before you trust a number

- **No lookahead.** A signal that fires today is traded tomorrow, so the backtest never acts on information it wouldn't have had yet.
- **No trading costs.** Commissions, taxes and slippage are all ignored, and trades are assumed to be instant and free. Real results would be worse than what you see here, and strategies that trade often are hit hardest.
- **Sharpe ratio uses a 0% risk-free rate.** It keeps the math simple, but it makes Sharpe look a bit better than it would against a real risk-free rate.
- **Prices are adjusted** for splits and dividends, and come from Yahoo Finance through `yfinance`. If a ticker fails to load, check the symbol and the date range.
- **A backtest is history, not a forecast.** Results depend heavily on which stocks and which dates you choose, so try a few before drawing conclusions.

This is an educational project, not investment advice.

## Ideas if you want to extend it

- Add a fifth page that overlays all four strategies' equity curves on one chart.
- Let the rotation strategy pick from a bigger universe, such as the S&P 500 sector ETFs, instead of individual stocks.
- Add transaction costs and slippage to the backtest.
