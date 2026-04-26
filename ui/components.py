"""
ui/components.py
Professional UI components — no emojis, icon-based, animation-aware.
"""

import streamlit as st


# ── Metric explanations ───────────────────────────────────────────────────
METRIC_EXPLANATIONS = {
    "Total Return (%)":              "The total percentage gain or loss from starting capital over the entire backtest period.",
    "Win Rate (%)":                  "Percentage of trades that resulted in a profit. 60% means 6 of every 10 trades were profitable.",
    "Max Drawdown (%)":              "The largest peak-to-trough portfolio decline. Measures the worst historical loss sustained.",
    "Total Trades":                  "Number of completed buy-sell pairs executed during the backtest period.",
    "Sharpe Ratio":                  "Return per unit of total volatility (annualised). Values above 1.0 are good; above 2.0 is excellent.",
    "Sortino Ratio":                 "Like Sharpe, but penalises only downward volatility. A fairer measure for asymmetric return profiles.",
    "Calmar Ratio":                  "Annualised return divided by max drawdown. Calmar > 1 means annual gains exceed the worst historical loss.",
    "Profit Factor":                 "Total gross profit divided by total gross loss. Values above 1.5 indicate a consistent positive edge.",
    "Avg Win (£)":                   "Average profit per winning trade across the full backtest.",
    "Avg Loss (£)":                  "Average loss per losing trade. Compare to Avg Win for the reward-to-risk ratio.",
    "Max Drawdown Duration (days)":  "Longest consecutive period the portfolio remained below its previous peak.",
}


def metric_card(label: str, value, show_sign: bool = False):
    """Renders a styled metric card with tooltip."""
    tooltip = METRIC_EXPLANATIONS.get(label, "")
    fmt = value
    if isinstance(value, float):
        fmt = f"{value:+.2f}" if show_sign else f"{value:.2f}"
    st.metric(label=label, value=fmt, help=tooltip)


# ── Indicator guides ──────────────────────────────────────────────────────
INDICATOR_GUIDES = {
    "RSI": {
        "name": "Relative Strength Index (RSI)",
        "type": "Momentum Oscillator",
        "best_for": "Range-bound markets. Stocks that oscillate predictably without strong directional trends.",
        "logic": "RSI measures the speed of recent price changes on a 0–100 scale. Below 30 = oversold (buy). Above 70 = overbought (sell).",
        "pitfall": "In a sustained bull run, RSI can remain overbought for months — generating sell signals while price continues rising.",
        "parameter_tip": "Period 14 is standard. Shorter (8–10) = more sensitive. Longer (18–25) = smoother but slower.",
    },
    "SMA_CROSSOVER": {
        "name": "Simple Moving Average Crossover",
        "type": "Trend-Following",
        "best_for": "Trending markets with clear directional momentum lasting weeks or months.",
        "logic": "When the fast MA crosses above the slow MA, momentum shifts bullish (Buy). When it crosses below (Sell).",
        "pitfall": "Generates whipsaws in sideways markets — false signals that erode capital through repeated small losses.",
        "parameter_tip": "Common pairs: 10/50 (short-term), 20/100 (medium), 50/200 (golden cross). Wider gap = fewer but cleaner signals.",
    },
    "BOLLINGER_BANDS": {
        "name": "Bollinger Bands",
        "type": "Mean-Reversion",
        "best_for": "Mean-reverting markets. Stocks that reliably return to an average after temporary deviations.",
        "logic": "Three lines: centre = N-day MA; upper/lower = MA ± K standard deviations. Price below lower band = statistically cheap (buy).",
        "pitfall": "In a downtrend, price can 'walk the band' — touching the lower band repeatedly while continuing to fall.",
        "parameter_tip": "Period 20, StdDev 2.0 are the classic settings. Wider (2.5) = fewer signals. Narrower (1.5) = more noise.",
    },
    "MACD": {
        "name": "Moving Average Convergence Divergence",
        "type": "Momentum / Trend",
        "best_for": "Catching the start or end of a sustained directional move in trending markets.",
        "logic": "Difference between a fast and slow EMA. MACD crossing above its signal line = Buy. Below = Sell.",
        "pitfall": "MACD is lagging — it confirms trends rather than predicting them. Choppy markets produce many false crossovers.",
        "parameter_tip": "Standard 12/26/9. Fast traders use 8/17/9. Smaller signal period = more reactive but prone to whipsaws.",
    },
    "ATR_TRAILING": {
        "name": "ATR Trailing Stop",
        "type": "Volatility-Adaptive Trend-Following",
        "best_for": "Trending markets with significant volatility. Stop distance adapts dynamically to price behaviour.",
        "logic": "ATR measures daily volatility. Trailing stop = Price − (ATR × Multiplier). Stop rises as price rises, locking in profit.",
        "pitfall": "Too small a multiplier on a volatile stock causes constant stop-outs. Too large gives back too much profit before exit.",
        "parameter_tip": "Multiplier 2–3 for moderate volatility. 3.5–5 for highly volatile stocks. ATR Period 14 is standard.",
    },
}


def indicator_guide(indicator: str):
    """Renders a collapsible professional indicator reference panel."""
    guide = INDICATOR_GUIDES.get(indicator)
    if not guide:
        return
    with st.expander(f"Strategy Reference — {guide['name']}", expanded=False):
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"**Type:** {guide['type']}")
            st.markdown(f"**Best For:** {guide['best_for']}")
            st.markdown(f"**Parameter Guidance:** {guide['parameter_tip']}")
        with c2:
            st.markdown(f"**Logic:** {guide['logic']}")
            st.markdown(f"**Common Pitfall:** {guide['pitfall']}")


# ── Glossary ──────────────────────────────────────────────────────────────
GLOSSARY = {
    "Backtest":          "Simulating a strategy on historical data to evaluate past performance. Not a guarantee of future results.",
    "Signal":            "A condition that triggers a buy or sell. E.g., RSI crossing below 30 is a buy signal.",
    "Stop Loss":         "An automatic sell triggered when the asset falls a set % below entry price. Limits downside.",
    "Take Profit":       "An automatic sell triggered when the asset rises a set % above entry. Locks in gains.",
    "Drawdown":          "Percentage decline from a portfolio's peak to its trough. A 20% drawdown = £10,000 falls to £8,000.",
    "Sharpe Ratio":      "Annualised return divided by annualised volatility. Higher = better risk-adjusted performance.",
    "Win Rate":          "Percentage of profitable trades. A 40% win rate can still be profitable if average wins exceed average losses.",
    "Profit Factor":     "Total gains from winners divided by total losses from losers. PF > 1.5 is generally considered strong.",
    "Equity Curve":      "Portfolio value plotted over time. A consistently rising curve indicates a well-performing strategy.",
    "Overfitting":       "When a strategy is so precisely tuned to historical data it memorises past noise rather than real patterns.",
    "Volatility":        "Statistical measure of price movement magnitude. High = large swings. Low = gradual, stable moves.",
    "Alpha":             "Return in excess of a benchmark (e.g., S&P 500). Positive alpha = the strategy beats buy-and-hold.",
}


def glossary_expander():
    with st.expander("Reference — Key Terms", expanded=False):
        for term, definition in GLOSSARY.items():
            st.markdown(f"**{term}** — {definition}")
            st.markdown("---")


# ── Period Selector ───────────────────────────────────────────────────────
PERIOD_OPTIONS = {
    "3 Months": "3mo",
    "6 Months": "6mo",
    "1 Year":   "1y",
    "2 Years":  "2y",
    "5 Years":  "5y",
}


def period_selector(key: str = "period", default: str = "1 Year") -> str:
    label = st.selectbox(
        "Historical Period",
        list(PERIOD_OPTIONS.keys()),
        index=list(PERIOD_OPTIONS.keys()).index(default),
        key=key,
        help="How far back to fetch market data. Longer periods give more trades and statistical reliability.",
    )
    return PERIOD_OPTIONS[label]


# ── HTML Helpers ──────────────────────────────────────────────────────────

def section_header(title: str):
    """Renders a professional section divider with animated underline."""
    st.markdown(
        f"<div class='ql-section'>{title}</div>",
        unsafe_allow_html=True,
    )


def status_badge(status: str, text: str):
    """Renders a colour-coded status badge (pass/warn/fail/info)."""
    icons = {"pass": "✓", "warn": "!", "fail": "✕", "info": "i"}
    icon = icons.get(status, "·")
    st.markdown(
        f"<span class='ql-badge ql-badge-{status}'>{icon} {text}</span>",
        unsafe_allow_html=True,
    )


def live_indicator(label: str = "Live Data"):
    """Renders a pulsing live-data indicator."""
    st.markdown(
        f"<div style='display:flex;align-items:center;gap:7px;'>"
        f"<span class='ql-live-dot'></span>"
        f"<span style='font-size:10px;font-weight:700;letter-spacing:0.1em;"
        f"text-transform:uppercase;color:#8899b4;'>{label}</span>"
        f"</div>",
        unsafe_allow_html=True,
    )


def hero_card(title: str, subtitle: str, stats: list[tuple]):
    """
    Renders an animated gradient hero card.
    stats: list of (label, value) tuples shown as KPI row.
    """
    stats_html = "".join(
        f"<div style='flex:1;min-width:100px'>"
        f"<div class='ql-kpi'>{v}</div>"
        f"<div class='ql-kpi-label'>{l}</div>"
        f"</div>"
        for l, v in stats
    )
    st.markdown(
        f"<div class='ql-hero-card'>"
        f"<div style='font-size:0.78rem;font-weight:700;letter-spacing:0.08em;"
        f"text-transform:uppercase;color:#3b82f6;margin-bottom:4px'>{title}</div>"
        f"<div style='font-size:1.1rem;font-weight:700;color:#eaf0fb;margin-bottom:16px'>{subtitle}</div>"
        f"<div style='display:flex;gap:24px;flex-wrap:wrap'>{stats_html}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )


def scorecard_display(grade: str, overall: float, components: dict, verdict: str):
    """Renders the animated A-F scorecard."""
    colors = {
        "A": "#10b981", "B": "#3b82f6", "C": "#f59e0b", "D": "#f43f5e", "F": "#f43f5e"
    }
    color = colors.get(grade[0], "#8899b4")

    bars_html = ""
    for name, val in components.items():
        w = int(val)
        bars_html += (
            f"<div style='margin-bottom:10px'>"
            f"<div style='display:flex;justify-content:space-between;margin-bottom:4px'>"
            f"<span style='font-size:10px;font-weight:600;letter-spacing:0.07em;"
            f"text-transform:uppercase;color:#8899b4'>{name}</span>"
            f"<span style='font-family:JetBrains Mono,monospace;font-size:11px;"
            f"font-weight:500;color:{color}'>{val:.0f}</span>"
            f"</div>"
            f"<div style='background:rgba(255,255,255,0.06);border-radius:2px;height:4px'>"
            f"<div style='background:{color};width:{w}%;height:4px;border-radius:2px;"
            f"transition:width 0.8s ease;box-shadow:0 0 8px {color}55'></div>"
            f"</div></div>"
        )

    st.markdown(
        f"<div style='display:flex;gap:28px;align-items:flex-start;"
        f"background:rgba(255,255,255,0.025);border:1px solid rgba(255,255,255,0.07);"
        f"border-radius:8px;padding:20px 24px;'>"
        f"<div style='text-align:center;min-width:70px'>"
        f"<div class='ql-grade' style='color:{color}'>{grade}</div>"
        f"<div style='font-size:9px;font-weight:700;letter-spacing:0.1em;"
        f"text-transform:uppercase;color:#8899b4;margin-top:4px'>Score</div>"
        f"<div style='font-family:JetBrains Mono,monospace;font-size:13px;"
        f"color:{color};margin-top:4px'>{overall:.0f}/100</div>"
        f"</div>"
        f"<div style='flex:1'>{bars_html}"
        f"<div style='font-size:11.5px;color:#8899b4;margin-top:12px;"
        f"line-height:1.5;border-top:1px solid rgba(255,255,255,0.06);"
        f"padding-top:10px'>{verdict}</div>"
        f"</div></div>",
        unsafe_allow_html=True,
    )
