"""
ui/charts.py
All Plotly chart builders for Quant Lab.
Premium dark theme — no emojis, professional fintech aesthetic.
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
import vectorbt as vbt

# ── Shared design tokens ─────────────────────────────────────────────────────
_BG        = "rgba(13,17,23,0)"
_BG_PAPER  = "rgba(7,9,15,0)"
_GRID      = "rgba(255,255,255,0.04)"
_BORDER    = "rgba(255,255,255,0.08)"
_TEXT      = "#8899b4"
_TEXT_HI   = "#eaf0fb"
_ACCENT    = "#3b82f6"
_ACCENT2   = "#06b6d4"
_GREEN     = "#10b981"
_RED       = "#f43f5e"
_YELLOW    = "#f59e0b"
_FONT      = "Inter, -apple-system, sans-serif"
_MONO      = "JetBrains Mono, monospace"

_PALETTE = [
    "#3b82f6", "#06b6d4", "#10b981", "#f59e0b",
    "#a855f7", "#f43f5e", "#84cc16", "#fb923c",
]


def _base_layout(**overrides) -> dict:
    """Returns a shared base layout dict for all charts."""
    base = dict(
        template="plotly_dark",
        paper_bgcolor=_BG_PAPER,
        plot_bgcolor=_BG,
        margin=dict(l=48, r=24, t=52, b=40),
        font=dict(family=_FONT, color=_TEXT, size=11),
        title_font=dict(family=_FONT, color=_TEXT_HI, size=13, weight=600),
        legend=dict(
            bgcolor="rgba(13,17,23,0.7)",
            bordercolor=_BORDER,
            borderwidth=1,
            font=dict(family=_FONT, size=10.5, color=_TEXT),
        ),
        xaxis=dict(
            gridcolor=_GRID,
            zerolinecolor=_BORDER,
            linecolor=_BORDER,
            tickfont=dict(family=_MONO, size=10, color=_TEXT),
        ),
        yaxis=dict(
            gridcolor=_GRID,
            zerolinecolor=_BORDER,
            linecolor=_BORDER,
            tickfont=dict(family=_MONO, size=10, color=_TEXT),
        ),
    )
    base.update(overrides)
    return base


# ── 1. Backtest Chart ────────────────────────────────────────────────────────
def create_backtest_chart(portfolio: vbt.Portfolio, price_data: pd.DataFrame) -> go.Figure:
    """
    Row 1: Candlestick with buy/sell markers.
    Row 2: Portfolio equity curve with fill gradient.
    """
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.04,
        row_heights=[0.65, 0.35],
        subplot_titles=("Price & Executed Trades", "Portfolio Equity Curve"),
    )

    # Candlestick
    fig.add_trace(go.Candlestick(
        x=price_data.index,
        open=price_data["Open"],
        high=price_data["High"],
        low=price_data["Low"],
        close=price_data["Close"],
        name="OHLC",
        increasing=dict(line=dict(color=_GREEN, width=1), fillcolor="rgba(16,185,129,0.45)"),
        decreasing=dict(line=dict(color=_RED,   width=1), fillcolor="rgba(244,63,94,0.45)"),
    ), row=1, col=1)

    # Trade markers
    orders_df = portfolio.orders.records_readable
    if not orders_df.empty:
        time_col = "Timestamp" if "Timestamp" in orders_df.columns else "Index"
        buys  = orders_df[orders_df["Side"] == "Buy"]
        sells = orders_df[orders_df["Side"] == "Sell"]

        if not buys.empty:
            fig.add_trace(go.Scatter(
                x=buys[time_col], y=buys["Price"],
                mode="markers",
                name="Buy",
                marker=dict(
                    symbol="triangle-up",
                    color=_GREEN,
                    size=10,
                    line=dict(width=1.5, color="#064e3b"),
                    opacity=0.95,
                ),
            ), row=1, col=1)

        if not sells.empty:
            fig.add_trace(go.Scatter(
                x=sells[time_col], y=sells["Price"],
                mode="markers",
                name="Sell",
                marker=dict(
                    symbol="triangle-down",
                    color=_RED,
                    size=10,
                    line=dict(width=1.5, color="#881337"),
                    opacity=0.95,
                ),
            ), row=1, col=1)

    # Equity curve
    equity = portfolio.value()
    fig.add_trace(go.Scatter(
        x=equity.index, y=equity.values,
        mode="lines",
        name="Portfolio Value",
        line=dict(color=_ACCENT, width=2),
        fill="tozeroy",
        fillcolor=f"rgba(59,130,246,0.07)",
    ), row=2, col=1)

    # Draw initial capital reference line
    init_cash = float(equity.iloc[0])
    fig.add_hline(
        y=init_cash, row=2, col=1,
        line=dict(color=_BORDER, width=1, dash="dot"),
        annotation_text="Baseline",
        annotation_font=dict(size=9.5, color=_TEXT),
        annotation_position="bottom right",
    )

    layout = _base_layout(height=540, title_text=None)
    layout["xaxis2"] = dict(gridcolor=_GRID, linecolor=_BORDER, tickfont=dict(family=_MONO, size=10, color=_TEXT))
    layout["yaxis"]  = dict(gridcolor=_GRID, linecolor=_BORDER, tickfont=dict(family=_MONO, size=10, color=_TEXT), title=dict(text="Price", font=dict(size=10.5, color=_TEXT)))
    layout["yaxis2"] = dict(gridcolor=_GRID, linecolor=_BORDER, tickfont=dict(family=_MONO, size=10, color=_TEXT), title=dict(text="Capital (£)", font=dict(size=10.5, color=_TEXT)))

    for ann in fig.layout.annotations:
        ann.font.color = _TEXT
        ann.font.size = 10

    fig.update_xaxes(rangeslider_visible=False)
    fig.update_layout(**layout)
    return fig


# ── 2. Screener Chart ────────────────────────────────────────────────────────
def create_screener_chart(screener_df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart — green positive, red negative."""
    df = screener_df[screener_df["Total Return (%)"].notna()].copy()
    df = df.sort_values("Total Return (%)", ascending=True)
    colors = [_GREEN if v >= 0 else _RED for v in df["Total Return (%)"]]
    # Convert hex colors to rgba with 80% opacity (Plotly rejects 8-digit hex)
    def _hex_to_rgba(hex_color: str, alpha: float = 0.8) -> str:
        r, g, b = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
        return f"rgba({r},{g},{b},{alpha})"

    fig = go.Figure(go.Bar(
        x=df["Total Return (%)"],
        y=df["Ticker"],
        orientation="h",
        marker=dict(
            color=[_hex_to_rgba(c) for c in colors],
            line=dict(color=colors, width=1.5),
        ),
        text=[f"{v:+.2f}%" for v in df["Total Return (%)"]],
        textposition="outside",
        textfont=dict(family=_MONO, size=10.5, color=_TEXT_HI),
        name="Total Return",
    ))

    fig.add_vline(x=0, line=dict(color=_BORDER, width=1.5, dash="dot"))

    fig.update_layout(**_base_layout(
        title_text="Strategy Return by Asset",
        xaxis_title="Total Return (%)",
        height=max(280, len(df) * 50),
        showlegend=False,
        margin=dict(l=80, r=80, t=50, b=40),
    ))
    return fig


# ── 3. Optimisation Heatmap ──────────────────────────────────────────────────
def create_optimization_heatmap(
    results_df: pd.DataFrame,
    x_param: str,
    y_param: str,
    value_col: str = "Return (%)",
) -> go.Figure:
    """2D heatmap of grid-search results with RdYlGn colorscale."""
    if results_df.empty or x_param not in results_df.columns or y_param not in results_df.columns:
        fig = go.Figure()
        fig.add_annotation(
            text="Insufficient data to render heatmap",
            showarrow=False,
            font=dict(size=13, color=_TEXT, family=_FONT),
        )
        fig.update_layout(**_base_layout())
        return fig

    pivot = results_df.pivot_table(index=y_param, columns=x_param, values=value_col, aggfunc="mean")

    colorscale = [
        [0.0,  "#f43f5e"],
        [0.3,  "#f59e0b"],
        [0.5,  "#1e293b"],
        [0.7,  "#06b6d4"],
        [1.0,  "#10b981"],
    ]

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=[str(v) for v in pivot.columns],
        y=[str(v) for v in pivot.index],
        colorscale=colorscale,
        zmid=0,
        text=[[f"{v:.1f}%" for v in row] for row in pivot.values],
        texttemplate="%{text}",
        textfont=dict(family=_MONO, size=10),
        colorbar=dict(
            title=dict(text=value_col, font=dict(family=_FONT, size=10.5, color=_TEXT)),
            tickfont=dict(family=_MONO, size=9.5, color=_TEXT),
            ticksuffix="%",
            bgcolor="rgba(13,17,23,0.8)",
            bordercolor=_BORDER,
            borderwidth=1,
        ),
    ))

    fig.update_layout(**_base_layout(
        title_text=f"Parameter Optimisation — {value_col}",
        xaxis_title=x_param,
        yaxis_title=y_param,
        height=480,
    ))
    return fig


# ── 4. Walk-Forward Chart ────────────────────────────────────────────────────
def create_walk_forward_chart(equity_curves: list[pd.Series]) -> go.Figure:
    """Overlaid equity curves from each test fold, each with fill."""
    fig = go.Figure()

    for i, curve in enumerate(equity_curves):
        color = _PALETTE[i % len(_PALETTE)]
        r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
        fig.add_trace(go.Scatter(
            x=curve.index,
            y=curve.values,
            mode="lines",
            name=f"Fold {i + 1}",
            line=dict(color=color, width=1.8),
            fill="tozeroy" if i == 0 else None,
            fillcolor=f"rgba({r},{g},{b},0.05)",
        ))

    fig.update_layout(**_base_layout(
        title_text="Walk-Forward — Out-of-Sample Equity Curves",
        xaxis_title="Date",
        yaxis_title="Portfolio Value (£)",
        height=400,
        legend=dict(
            orientation="h",
            yanchor="bottom", y=1.02,
            xanchor="right", x=1,
            font=dict(family=_FONT, size=10.5, color=_TEXT),
        ),
    ))
    return fig