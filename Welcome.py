"""
Welcome.py
----------
Entry point for the strategy-comparison site, and the welcome page
itself: four hover-expand cards, one per strategy, each linking into
its own page. The pages/ folder provides the left sidebar navigation
automatically.

Run with:
    streamlit run Welcome.py
"""

import streamlit as st

st.set_page_config(page_title="Strategy Lab", page_icon="\U0001F4CA", layout="wide")

st.markdown(
    """
    <style>
    .strategy-card { padding: 0.9rem 1.1rem 0.2rem 1.1rem; }
    .strategy-card h4 { margin-bottom: 0.1rem; }
    .strategy-card .teaser { opacity: 0.65; font-size: 0.88rem; margin-top: 0.1rem; }
    .strategy-card .details {
        max-height: 0;
        overflow: hidden;
        opacity: 0;
        font-size: 0.87rem;
        line-height: 1.45;
        margin-top: 0;
        transition: max-height 0.35s ease, opacity 0.35s ease, margin-top 0.35s ease;
    }
    .strategy-card:hover .details {
        max-height: 240px;
        opacity: 1;
        margin-top: 0.55rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("\U0001F4CA Strategy Lab")
st.caption(
    "Four backtested trading strategies, side by side. Hover a card to see how "
    "each one works, then open it to try it on your own tickers."
)
st.write("")

STRATEGIES = [
    {
        "icon": "\U0001F4C8",
        "name": "MA Crossover",
        "teaser": "Trend-following",
        "details": (
            "Goes long when the short-term moving average rises above the "
            "long-term moving average, and exits when it crosses back below. "
            "Rides sustained trends and sits out choppier stretches."
        ),
        "page": "pages/1_MA_Crossover.py",
    },
    {
        "icon": "\U0001F501",
        "name": "RSI Mean-Reversion",
        "teaser": "Counter-trend",
        "details": (
            "Buys when the Relative Strength Index drops below 30 (oversold, "
            "betting on a bounce) and exits once it climbs back above 70 "
            "(overbought). Behaves very differently from trend-following "
            "strategies, especially in choppy markets."
        ),
        "page": "pages/2_RSI_Mean_Reversion.py",
    },
    {
        "icon": "\U0001F4C9",
        "name": "Bollinger Bands",
        "teaser": "Volatility-based reversion",
        "details": (
            "Buys when price closes below a band set two standard deviations "
            "under its moving average, and exits once price climbs back above "
            "the middle band. Reacts to volatility, not just price direction."
        ),
        "page": "pages/3_Bollinger_Bands.py",
    },
    {
        "icon": "\U0001F504",
        "name": "Dual Momentum Rotation",
        "teaser": "Cross-sectional rotation",
        "details": (
            "On a set schedule, ranks your whole basket of tickers by trailing "
            "return and holds only the strongest ones -- but only if they're "
            "also beating the benchmark. Everything else sits in cash. A "
            "completely different shape of strategy from the other three."
        ),
        "page": "pages/4_Dual_Momentum_Rotation.py",
    },
]

slots = st.columns(2) + st.columns(2)

for slot, strat in zip(slots, STRATEGIES):
    with slot:
        with st.container(border=True):
            st.markdown(
                f"""
                <div class="strategy-card">
                    <h4>{strat['icon']} {strat['name']}</h4>
                    <div class="teaser">{strat['teaser']} &mdash; hover to see how it works</div>
                    <div class="details">{strat['details']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.page_link(strat["page"], label=f"Open {strat['name']} \u2192", width="stretch")
