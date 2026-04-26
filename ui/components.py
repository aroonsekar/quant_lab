"""
ui/components.py
Reusable UI components for Quant Lab — professional Bloomberg-style.
No emojis. All labels are uppercase, data fonts are monospace.
"""

import streamlit as st

# ---------------------------------------------------------------------------
# Metric Card
# ---------------------------------------------------------------------------

METRIC_EXPLANATIONS = {
    "Total Return (%)": "The total percentage gain or loss from the starting capital over the entire backtest period.",
    "Win Rate (%)": "Percentage of trades that resulted in a profit. A 60% win rate means 6 out of every 10 trades were profitable.",
    "Max Drawdown (%)": "The largest peak-to-trough decline in portfolio value. A measure of the worst historical loss sustained.",
    "Total Trades": "Number of completed buy-sell pairs executed during the backtest period.",
    "Sharpe Ratio": "Return per unit of total volatility. Values above 1.0 indicate good risk-adjusted performance; above 2.0 is excellent.",
    "Sortino Ratio": "Like Sharpe, but only penalises downward volatility. A fairer measure — large gains shouldn't count against the strategy.",
    "Calmar Ratio": "Annualised return divided by max drawdown. A Calmar > 1 means annual gains exceed the worst historical loss.",
    "Profit Factor": "Total gross profit divided by total gross loss. Values above 1.5 indicate a consistently profitable edge.",
    "Avg Win (£)": "The average profit made per winning trade across the entire backtest.",
    "Avg Loss (£)": "The average loss sustained per losing trade. Compare to Avg Win to assess the reward-to-risk ratio.",
    "Max Drawdown Duration (days)": "The longest consecutive period during which the portfolio was below its previous peak value.",
}


def metric_card(label: str, value, show_sign: bool = False):
    """
    Renders a Streamlit metric with an inline tooltip.
    Returns the delta color hint based on sign if show_sign is True.
    """
    tooltip = METRIC_EXPLANATIONS.get(label, "")
    fmt_value = value
    if isinstance(value, float):
        fmt_value = f"{value:+.2f}" if show_sign else f"{value:.2f}"
    st.metric(label=label, value=fmt_value, help=tooltip)


# ---------------------------------------------------------------------------
# Indicator Guide
# ---------------------------------------------------------------------------

INDICATOR_GUIDES = {
    "RSI": {
        "name": "Relative Strength Index (RSI)",
        "type": "Momentum Oscillator",
        "best_for": "Range-bound markets. Stocks that oscillate predictably without strong directional trends.",
        "logic": "RSI measures the speed and magnitude of recent price changes. It oscillates between 0 and 100. Below 30 = oversold (potential buy). Above 70 = overbought (potential sell).",
        "pitfall": "Performs poorly in strongly trending markets. In a bull run, RSI can stay overbought for months — generating sell signals while the price keeps rising.",
        "parameter_tip": "Period 14 is the standard. Shorter periods (8–10) make the indicator more sensitive but noisier. Longer periods (18–25) are smoother but slower to react.",
    },
    "SMA_CROSSOVER": {
        "name": "Simple Moving Average (SMA) Crossover",
        "type": "Trend-Following",
        "best_for": "Trending markets. Stocks with clear directional momentum lasting weeks or months.",
        "logic": "Two moving averages of different lengths. When the faster (shorter) MA crosses above the slower MA, momentum is shifting upward — Buy. When it crosses below — Sell.",
        "pitfall": "Generates 'whipsaws' in sideways markets — false signals that cost small amounts repeatedly. On a flat stock, a crossover strategy can bleed money slowly.",
        "parameter_tip": "Common pairs: 10/50 (short-term), 20/100 (medium-term), 50/200 (long-term 'golden cross'). Wider gaps = fewer signals, each more meaningful.",
    },
    "BOLLINGER_BANDS": {
        "name": "Bollinger Bands",
        "type": "Mean-Reversion",
        "best_for": "Mean-reverting markets. Stocks that reliably return to an average price after temporary deviations.",
        "logic": "Three lines: middle = N-day moving average; upper/lower = moving average ± K standard deviations. Price touching the lower band signals statistical cheapness (buy). Upper band = statistical expensiveness (sell).",
        "pitfall": "In a downtrend, price can 'walk the band' — touching the lower band repeatedly while continuing to fall. Each touch triggers a buy into a declining stock.",
        "parameter_tip": "Period 20, StdDev 2 are the classic settings (covers 95% of normal price action). Wider bands (2.5) = fewer signals, more selective. Narrower (1.5) = more frequent signals, more noise.",
    },
    "MACD": {
        "name": "Moving Average Convergence Divergence (MACD)",
        "type": "Momentum / Trend",
        "best_for": "Trending markets, especially when catching the start or end of a sustained directional move.",
        "logic": "Computes the difference between a fast and slow EMA. A Signal line (EMA of MACD) is then calculated. When MACD crosses above Signal → Buy. Below → Sell. The histogram shows the distance between the two.",
        "pitfall": "MACD is a lagging indicator — it confirms a trend rather than predicting it. In choppy markets, it generates many false crossovers.",
        "parameter_tip": "Standard settings: 12/26/9. Fast traders use 8/17/9. Reducing the signal period makes the strategy more reactive but prone to whipsaws.",
    },
    "ATR_TRAILING": {
        "name": "ATR Trailing Stop",
        "type": "Volatility-Adaptive Trend-Following",
        "best_for": "Trending markets with significant volatility. Adapts stop distance to the stock's actual price behaviour.",
        "logic": "ATR (Average True Range) measures daily price volatility. The strategy sets a trailing stop at Price − (ATR × Multiplier). As price rises, the stop rises with it, locking in profit. The strategy buys when price is above its trend MA.",
        "pitfall": "Too small a multiplier on a volatile stock generates constant stop-outs. Too large a multiplier gives back too much profit before exiting.",
        "parameter_tip": "Multiplier 2–3 for moderate volatility stocks. Use 3.5–5 for highly volatile stocks. ATR Period 14 is standard; shorter = more reactive to recent moves.",
    },
}


def indicator_guide(indicator: str):
    """Renders a collapsible, professional indicator reference panel."""
    guide = INDICATOR_GUIDES.get(indicator)
    if not guide:
        return
    with st.expander(f"Strategy Reference — {guide['name']}", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Type:** {guide['type']}")
            st.markdown(f"**Best For:** {guide['best_for']}")
        with col2:
            st.markdown(f"**Common Pitfall:** {guide['pitfall']}")
            st.markdown(f"**Parameter Guidance:** {guide['parameter_tip']}")
        st.markdown(f"**How It Works:** {guide['logic']}")


# ---------------------------------------------------------------------------
# Glossary
# ---------------------------------------------------------------------------

GLOSSARY = {
    "Backtest": "Simulating a strategy on historical data to evaluate how it would have performed. Not a guarantee of future results.",
    "Signal": "A condition that triggers the strategy to buy or sell. E.g., RSI crossing below 30 is a buy signal.",
    "Long / Long Position": "Buying an asset expecting the price to rise. You profit if the price goes up after you buy.",
    "Stop Loss": "An automatic sell order that triggers when the asset falls a specified percentage below your entry price. Limits losses.",
    "Take Profit": "An automatic sell order that triggers when the asset rises a specified percentage above your entry. Locks in gains.",
    "Drawdown": "The percentage decline from a portfolio's peak value to its subsequent trough. A 20% drawdown means falling from £10,000 to £8,000.",
    "Sharpe Ratio": "Risk-adjusted return: annualised return divided by annualised volatility. Higher = better risk-adjusted performance.",
    "Win Rate": "Percentage of trades that were profitable. Note: a 40% win rate can still be profitable if average wins are larger than average losses.",
    "Profit Factor": "Total gains from winning trades divided by total losses from losing trades. PF > 1.5 is generally considered good.",
    "Equity Curve": "A chart of portfolio value over time. A consistently rising curve = good. A jagged, declining curve = poor strategy.",
    "Overfitting": "When a strategy is tuned so precisely to historical data that it memorises past patterns rather than learning replicable rules. Use Walk-Forward testing to detect this.",
    "Volatility": "The statistical measure of how much a price moves. High volatility = large, frequent price swings. Low volatility = small, gradual moves.",
}


def glossary_expander():
    """Renders a professional glossary in the sidebar."""
    with st.expander("Glossary — Key Terms", expanded=False):
        for term, definition in GLOSSARY.items():
            st.markdown(f"**{term}** — {definition}")
            st.markdown("---")


# ---------------------------------------------------------------------------
# Period Selector
# ---------------------------------------------------------------------------

PERIOD_OPTIONS = {
    "3 Months": "3mo",
    "6 Months": "6mo",
    "1 Year": "1y",
    "2 Years": "2y",
    "5 Years": "5y",
}


def period_selector(key: str = "period", default: str = "1 Year") -> str:
    """Returns the yfinance period string for the selected label."""
    label = st.selectbox(
        "Historical Period",
        list(PERIOD_OPTIONS.keys()),
        index=list(PERIOD_OPTIONS.keys()).index(default),
        key=key,
        help="How far back to fetch market data. Longer periods give more trades and statistical reliability, but may include different market regimes.",
    )
    return PERIOD_OPTIONS[label]
