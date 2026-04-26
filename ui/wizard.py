"""
ui/wizard.py
Market Hypothesis Builder (3-question wizard → strategy) and Blueprint Library.
"""

import streamlit as st
from models.strategy import (
    StrategySchema, RSIParams, SMACrossoverParams,
    BollingerBandsParams, MACDParams, ATRTrailingParams,
)

# ─────────────────────────────────────────────────────────────────────────────
# Blueprint definitions
# ─────────────────────────────────────────────────────────────────────────────
BLUEPRINTS = [
    {
        "id": "bp_rsi_bounce",
        "name": "🔁 The Bounce Hunter",
        "category": "Conservative",
        "tagline": "Buy the dip, sell the recovery",
        "best_for": "Large-cap stable stocks (banks, energy, utilities)",
        "not_for": "High-growth tech stocks with no earnings",
        "market_condition": "Sideways or mildly trending",
        "story": (
            "When a stock falls sharply, it often snaps back. RSI measures how 'oversold' a stock is — "
            "below 30 usually means it has fallen too fast, and buyers tend to step in. "
            "This strategy buys those dips and exits when the stock recovers."
        ),
        "schema": StrategySchema(
            ticker="BP.L",
            strategy_params=RSIParams(indicator="RSI", period=14, buy_threshold=30.0, sell_threshold=65.0),
            take_profit_pct=6.0,
            stop_loss_pct=4.0,
        ),
    },
    {
        "id": "bp_sma_trend",
        "name": "📈 The Trend Rider",
        "category": "Moderate",
        "tagline": "Ride the wave when momentum builds",
        "best_for": "Mid-cap growth stocks in bull markets",
        "not_for": "Choppy, sideways markets (generates whipsaws)",
        "market_condition": "Strong sustained trend",
        "story": (
            "When a fast moving average crosses above a slow one, momentum has shifted bullish. "
            "You ride the trend until the crossover reverses. Simple, time-tested, and widely used "
            "by professional fund managers."
        ),
        "schema": StrategySchema(
            ticker="AAPL",
            strategy_params=SMACrossoverParams(indicator="SMA_CROSSOVER", fast_window=10, slow_window=50),
            take_profit_pct=10.0,
            stop_loss_pct=5.0,
        ),
    },
    {
        "id": "bp_bb_breakout",
        "name": "💥 The Breakout Trader",
        "category": "Aggressive",
        "tagline": "Catch sharp moves before they happen",
        "best_for": "Volatile stocks, earnings seasons",
        "not_for": "Low-volatility, slow-moving stocks",
        "market_condition": "High volatility periods",
        "story": (
            "Bollinger Bands mark the 'normal' price range. When price breaks below the lower band, "
            "it's statistically unusual — a snap-back is likely. "
            "This strategy captures those sharp reversals."
        ),
        "schema": StrategySchema(
            ticker="TSLA",
            strategy_params=BollingerBandsParams(indicator="BOLLINGER_BANDS", period=20, std_dev=2.0),
            take_profit_pct=8.0,
            stop_loss_pct=4.0,
        ),
    },
    {
        "id": "bp_macd_momentum",
        "name": "⚡ The Momentum Catcher",
        "category": "Moderate",
        "tagline": "Trade when momentum confirms direction",
        "best_for": "Large-cap stocks with strong earnings trends",
        "not_for": "Penny stocks or highly speculative assets",
        "market_condition": "Trending with clear momentum",
        "story": (
            "MACD tracks the difference between two moving averages. When the MACD line crosses "
            "above its signal line, short-term momentum is accelerating — a reliable early signal "
            "for continuation moves."
        ),
        "schema": StrategySchema(
            ticker="MSFT",
            strategy_params=MACDParams(indicator="MACD", fast_period=12, slow_period=26, signal_period=9),
            take_profit_pct=8.0,
            stop_loss_pct=5.0,
        ),
    },
    {
        "id": "bp_atr_conservative",
        "name": "🛡️ The Capital Protector",
        "category": "Conservative",
        "tagline": "Trend-following with smart trailing stops",
        "best_for": "Any trending stock — excellent for beginners",
        "not_for": "Very short time horizons (under 3 months of data)",
        "market_condition": "Trending markets (works both bull and bear)",
        "story": (
            "ATR Trailing Stop combines trend-following with dynamic risk management. "
            "It only buys when the stock is in an uptrend, and uses a volatility-adjusted "
            "trailing stop to exit — protecting profits automatically as the stock rises."
        ),
        "schema": StrategySchema(
            ticker="SHEL.L",
            strategy_params=ATRTrailingParams(indicator="ATR_TRAILING", period=14, multiplier=3.0, ma_window=20),
            take_profit_pct=12.0,
            stop_loss_pct=6.0,
        ),
    },
]

# ─────────────────────────────────────────────────────────────────────────────
# Hypothesis → Strategy mapping
# ─────────────────────────────────────────────────────────────────────────────
def _hypothesis_to_schema(ticker: str, belief: str, horizon: str, risk: str) -> StrategySchema:
    """Maps questionnaire answers to a pre-configured StrategySchema."""
    sl_map = {"Tight (2–3%)": 2.5, "Medium (4–6%)": 5.0, "Wide (8–12%)": 10.0}
    tp_map = {"Tight (2–3%)": 5.0, "Medium (4–6%)": 8.0, "Wide (8–12%)": 15.0}
    sl = sl_map.get(risk, 5.0)
    tp = tp_map.get(risk, 8.0)

    if belief == "📉 It has fallen too much and will bounce back (Mean Reversion)":
        period = 7 if horizon == "A few days" else 14
        buy_t = 25.0 if horizon == "A few days" else 30.0
        return StrategySchema(
            ticker=ticker,
            strategy_params=RSIParams(indicator="RSI", period=period, buy_threshold=buy_t, sell_threshold=68.0),
            take_profit_pct=tp, stop_loss_pct=sl,
        )
    elif belief == "📈 It is rising strongly and I want to ride the trend (Momentum)":
        fast = 5 if horizon == "A few days" else (10 if horizon == "A few weeks" else 20)
        slow = 20 if horizon == "A few days" else (50 if horizon == "A few weeks" else 100)
        return StrategySchema(
            ticker=ticker,
            strategy_params=SMACrossoverParams(indicator="SMA_CROSSOVER", fast_window=fast, slow_window=slow),
            take_profit_pct=tp, stop_loss_pct=sl,
        )
    elif belief == "💥 It has been very quiet and is about to make a big move (Breakout)":
        return StrategySchema(
            ticker=ticker,
            strategy_params=BollingerBandsParams(indicator="BOLLINGER_BANDS", period=20, std_dev=2.0),
            take_profit_pct=tp, stop_loss_pct=sl,
        )
    elif belief == "📊 The trend is shifting — I want to catch the new direction (Trend Change)":
        return StrategySchema(
            ticker=ticker,
            strategy_params=MACDParams(indicator="MACD", fast_period=12, slow_period=26, signal_period=9),
            take_profit_pct=tp, stop_loss_pct=sl,
        )
    else:
        # Default: safe ATR
        return StrategySchema(
            ticker=ticker,
            strategy_params=ATRTrailingParams(indicator="ATR_TRAILING", period=14, multiplier=3.0, ma_window=20),
            take_profit_pct=tp, stop_loss_pct=sl,
        )


# ─────────────────────────────────────────────────────────────────────────────
# UI Components
# ─────────────────────────────────────────────────────────────────────────────

def render_hypothesis_builder() -> StrategySchema | None:
    """
    Renders the 3-step Market Hypothesis Builder questionnaire.
    Returns a StrategySchema if the user submits, else None.
    """
    st.markdown("#### 🧠 Market Hypothesis Builder")
    st.caption("Answer 3 questions — we'll build a strategy from your belief.")

    ticker = st.text_input(
        "Which stock are you interested in?",
        value="BP.L",
        key="hyp_ticker",
        help="Use '.L' for London stocks (e.g., BP.L). US stocks use plain symbols (e.g., AAPL)."
    )

    belief = st.radio(
        "What's your trading belief about this stock?",
        options=[
            "📉 It has fallen too much and will bounce back (Mean Reversion)",
            "📈 It is rising strongly and I want to ride the trend (Momentum)",
            "💥 It has been very quiet and is about to make a big move (Breakout)",
            "📊 The trend is shifting — I want to catch the new direction (Trend Change)",
            "🤷 I'm not sure — just build me something sensible",
        ],
        key="hyp_belief",
    )

    col1, col2 = st.columns(2)
    with col1:
        horizon = st.selectbox(
            "How long would you hold a trade?",
            ["A few days", "A few weeks", "A few months"],
            key="hyp_horizon",
        )
    with col2:
        risk = st.selectbox(
            "How much loss on one trade can you stomach?",
            ["Tight (2–3%)", "Medium (4–6%)", "Wide (8–12%)"],
            index=1,
            key="hyp_risk",
        )

    if st.button("🔨 Build My Strategy", use_container_width=True, type="primary", key="hyp_build"):
        schema = _hypothesis_to_schema(ticker.strip().upper(), belief, horizon, risk)
        indicator = schema.strategy_params.indicator
        st.success(
            f"✅ Strategy built: **{indicator}** on **{schema.ticker}** "
            f"| SL: {schema.stop_loss_pct}% | TP: {schema.take_profit_pct}%"
        )
        with st.expander("View generated parameters"):
            st.json(schema.model_dump())
        return schema

    return None


def render_blueprint_library() -> StrategySchema | None:
    """
    Renders the Blueprint Library. Returns a selected StrategySchema or None.
    """
    st.markdown("#### 📐 Strategy Blueprint Library")
    st.caption("Start from a proven template — customise from there.")

    categories = ["All", "Conservative", "Moderate", "Aggressive"]
    selected_cat = st.segmented_control("Filter by risk level", categories, default="All", key="bp_cat")

    selected_schema = None
    filtered = BLUEPRINTS if selected_cat == "All" else [b for b in BLUEPRINTS if b["category"] == selected_cat]

    for bp in filtered:
        with st.container(border=True):
            col_title, col_cat = st.columns([4, 1])
            with col_title:
                st.markdown(f"**{bp['name']}**  \n*{bp['tagline']}*")
            with col_cat:
                cat_color = {"Conservative": "🟢", "Moderate": "🟡", "Aggressive": "🔴"}.get(bp["category"], "⚪")
                st.markdown(f"{cat_color} {bp['category']}")

            st.markdown(bp["story"])

            c1, c2, c3 = st.columns(3)
            c1.info(f"✅ **Best for:** {bp['best_for']}")
            c2.warning(f"⚠️ **Avoid if:** {bp['not_for']}")
            c3.info(f"📊 **Market:** {bp['market_condition']}")

            with st.expander("View Parameters"):
                p = bp["schema"].strategy_params.model_dump()
                p["take_profit_pct"] = bp["schema"].take_profit_pct
                p["stop_loss_pct"] = bp["schema"].stop_loss_pct
                st.json(p)

            if st.button(f"Load Blueprint → {bp['schema'].ticker}", key=f"load_{bp['id']}", type="secondary"):
                selected_schema = bp["schema"]
                st.success(f"Blueprint loaded: **{bp['name']}** on **{bp['schema'].ticker}**")

    return selected_schema
