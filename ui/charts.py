"""
ui/charts.py
All Plotly chart builders for Quant Lab.
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
import vectorbt as vbt


# ---------------------------------------------------------------------------
# 1. Main Backtest Chart (Candlestick + Trade Markers + Equity Curve)
# ---------------------------------------------------------------------------

def create_backtest_chart(portfolio: vbt.Portfolio, price_data: pd.DataFrame) -> go.Figure:
    """
    Row 1: Candlestick chart with executed Buy/Sell trade markers.
    Row 2: Portfolio equity curve.
    """
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        row_heights=[0.68, 0.32],
        subplot_titles=("Price & Trade Signals", "Equity Curve (Portfolio Value)"),
    )

    # Candlestick
    fig.add_trace(go.Candlestick(
        x=price_data.index,
        open=price_data["Open"],
        high=price_data["High"],
        low=price_data["Low"],
        close=price_data["Close"],
        name="Price",
        increasing_line_color="#26a69a",
        decreasing_line_color="#ef5350",
    ), row=1, col=1)

    # Trade markers
    orders_df = portfolio.orders.records_readable
    if not orders_df.empty:
        time_col = "Timestamp" if "Timestamp" in orders_df.columns else "Index"
        buys = orders_df[orders_df["Side"] == "Buy"]
        sells = orders_df[orders_df["Side"] == "Sell"]

        if not buys.empty:
            fig.add_trace(go.Scatter(
                x=buys[time_col], y=buys["Price"],
                mode="markers",
                marker=dict(symbol="triangle-up", color="#00E676", size=13,
                            line=dict(width=1, color="#1B5E20")),
                name="Buy",
            ), row=1, col=1)

        if not sells.empty:
            fig.add_trace(go.Scatter(
                x=sells[time_col], y=sells["Price"],
                mode="markers",
                marker=dict(symbol="triangle-down", color="#FF5252", size=13,
                            line=dict(width=1, color="#B71C1C")),
                name="Sell",
            ), row=1, col=1)

    # Equity curve
    equity = portfolio.value()
    fig.add_trace(go.Scatter(
        x=equity.index, y=equity,
        mode="lines",
        line=dict(color="#29B6F6", width=2),
        fill="tozeroy",
        fillcolor="rgba(41, 182, 246, 0.08)",
        name="Portfolio Value (£)",
    ), row=2, col=1)

    _apply_dark_theme(fig)
    fig.update_yaxes(title_text="Price", row=1, col=1)
    fig.update_yaxes(title_text="Capital (£)", row=2, col=1)
    fig.update_xaxes(rangeslider_visible=False)
    return fig


# ---------------------------------------------------------------------------
# 2. Screener Chart
# ---------------------------------------------------------------------------

def create_screener_chart(screener_df: pd.DataFrame) -> go.Figure:
    """
    Horizontal bar chart ranking tickers by total return.
    Green = positive return, Red = negative return.
    """
    df = screener_df[screener_df["Total Return (%)"].notna()].copy()
    df = df.sort_values("Total Return (%)", ascending=True)

    colors = ["#EF5350" if v < 0 else "#26A69A" for v in df["Total Return (%)"]]

    fig = go.Figure(go.Bar(
        x=df["Total Return (%)"],
        y=df["Ticker"],
        orientation="h",
        marker=dict(color=colors, line=dict(width=0)),
        text=[f"{v:.1f}%" for v in df["Total Return (%)"]],
        textposition="outside",
        name="Total Return",
    ))

    fig.add_vline(x=0, line_width=1, line_color="rgba(255,255,255,0.3)")

    _apply_dark_theme(fig)
    fig.update_layout(
        title_text="Strategy Return by Ticker",
        xaxis_title="Total Return (%)",
        yaxis_title="",
        height=max(300, len(df) * 55),
        showlegend=False,
    )
    return fig


# ---------------------------------------------------------------------------
# 3. Optimization Heatmap
# ---------------------------------------------------------------------------

def create_optimization_heatmap(
    results_df: pd.DataFrame,
    x_param: str,
    y_param: str,
    value_col: str = "Return (%)",
) -> go.Figure:
    """
    2D heatmap of grid-search results.
    x / y axes = the two parameter names; color = metric value.
    """
    if results_df.empty or x_param not in results_df.columns or y_param not in results_df.columns:
        fig = go.Figure()
        fig.add_annotation(text="Not enough data for heatmap", showarrow=False,
                           font=dict(size=16, color="white"))
        _apply_dark_theme(fig)
        return fig

    pivot = results_df.pivot_table(index=y_param, columns=x_param, values=value_col, aggfunc="mean")

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=[str(v) for v in pivot.columns],
        y=[str(v) for v in pivot.index],
        colorscale="RdYlGn",
        zmid=0,
        text=[[f"{v:.1f}%" for v in row] for row in pivot.values],
        texttemplate="%{text}",
        colorbar=dict(title="Return (%)", ticksuffix="%"),
    ))

    _apply_dark_theme(fig)
    fig.update_layout(
        title_text=f"Parameter Optimisation Heatmap — {value_col}",
        xaxis_title=x_param,
        yaxis_title=y_param,
        height=500,
    )
    return fig


# ---------------------------------------------------------------------------
# 4. Walk-Forward Chart
# ---------------------------------------------------------------------------

def create_walk_forward_chart(equity_curves: list[pd.Series]) -> go.Figure:
    """
    Overlays the equity curve from each test fold on a single chart.
    Each fold gets a distinct color.
    """
    palette = ["#29B6F6", "#66BB6A", "#FFA726", "#AB47BC", "#EF5350",
               "#26C6DA", "#D4E157", "#FF7043"]

    fig = go.Figure()
    for i, curve in enumerate(equity_curves):
        color = palette[i % len(palette)]
        fig.add_trace(go.Scatter(
            x=curve.index,
            y=curve.values,
            mode="lines",
            name=f"Fold {i + 1} (Test)",
            line=dict(color=color, width=2),
        ))

    _apply_dark_theme(fig)
    fig.update_layout(
        title_text="Walk-Forward Out-of-Sample Equity Curves",
        xaxis_title="Date",
        yaxis_title="Portfolio Value (£)",
        height=420,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


# ---------------------------------------------------------------------------
# Theme helper
# ---------------------------------------------------------------------------

def _apply_dark_theme(fig: go.Figure):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(14,17,23,0)",
        plot_bgcolor="rgba(14,17,23,0)",
        margin=dict(l=40, r=40, t=50, b=40),
        font=dict(family="Inter, Arial, sans-serif", color="#E0E0E0"),
    )