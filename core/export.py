"""
core/export.py
Builds downloadable export payloads for backtest results.
Supports: metrics CSV, trade log CSV, full JSON report, chart HTML.
"""

import json
import io
import csv
from datetime import datetime

import pandas as pd
import vectorbt as vbt

from models.strategy import StrategySchema


def _ts() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


# ── 1. Metrics CSV ────────────────────────────────────────────────────────────
def build_metrics_csv(metrics: dict, schema: StrategySchema) -> bytes:
    """Returns a UTF-8 CSV of all backtest metrics as bytes."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Metric", "Value"])
    writer.writerow(["Ticker", schema.ticker])
    writer.writerow(["Indicator", schema.strategy_params.indicator])
    writer.writerow(["Stop Loss (%)", schema.stop_loss_pct])
    writer.writerow(["Take Profit (%)", schema.take_profit_pct])
    writer.writerow([])
    for k, v in metrics.items():
        writer.writerow([k, v])
    return buf.getvalue().encode("utf-8")


# ── 2. Trade Log CSV ──────────────────────────────────────────────────────────
def build_trade_log_csv(portfolio: vbt.Portfolio, schema: StrategySchema) -> bytes:
    """Returns a UTF-8 CSV of all executed trades."""
    orders = portfolio.orders.records_readable

    if orders.empty:
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["No trades executed in this backtest."])
        return buf.getvalue().encode("utf-8")

    # Standardise timestamp column name
    time_col = "Timestamp" if "Timestamp" in orders.columns else "Index"

    cols = [time_col, "Side", "Price", "Size", "Fees"]
    available = [c for c in cols if c in orders.columns]
    df = orders[available].copy()
    df.rename(columns={time_col: "Date"}, inplace=True)
    df.insert(0, "Ticker", schema.ticker)
    df.insert(1, "Indicator", schema.strategy_params.indicator)

    buf = io.StringIO()
    df.to_csv(buf, index=False)
    return buf.getvalue().encode("utf-8")


# ── 3. Equity Curve CSV ───────────────────────────────────────────────────────
def build_equity_csv(portfolio: vbt.Portfolio) -> bytes:
    """Returns a UTF-8 CSV of the daily portfolio equity curve."""
    equity = portfolio.value()
    df = equity.reset_index()
    df.columns = ["Date", "Portfolio Value (£)"]
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    return buf.getvalue().encode("utf-8")


# ── 4. Full JSON Report ───────────────────────────────────────────────────────
def build_json_report(
    schema: StrategySchema,
    metrics: dict,
    portfolio: vbt.Portfolio,
    scorecard: dict,
    ai_analysis: str | None = None,
) -> bytes:
    """Returns a structured JSON report combining strategy, metrics, scorecard, and trade log."""
    orders = portfolio.orders.records_readable
    time_col = "Timestamp" if "Timestamp" in orders.columns else "Index"

    trades = []
    if not orders.empty:
        for _, row in orders.iterrows():
            trades.append({
                "date":  str(row.get(time_col, "")),
                "side":  str(row.get("Side", "")),
                "price": float(row.get("Price", 0)),
                "size":  float(row.get("Size", 0)),
            })

    report = {
        "generated_at": datetime.now().isoformat(),
        "strategy": schema.model_dump(),
        "metrics": {k: (float(v) if isinstance(v, (int, float)) else str(v)) for k, v in metrics.items()},
        "scorecard": {
            "grade":         scorecard.get("grade"),
            "overall_score": scorecard.get("overall_score"),
            "components":    scorecard.get("component_scores", {}),
            "verdict":       scorecard.get("verdict"),
        },
        "trade_log":   trades,
        "ai_analysis": ai_analysis or "Not generated.",
    }
    return json.dumps(report, indent=2).encode("utf-8")


# ── 5. Chart HTML ─────────────────────────────────────────────────────────────
def build_chart_html(fig) -> bytes:
    """Returns a self-contained interactive HTML file of the Plotly chart."""
    return fig.to_html(include_plotlyjs="cdn", full_html=True).encode("utf-8")
