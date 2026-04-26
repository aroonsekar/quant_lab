"""
core/metrics.py
Computes advanced risk-adjusted performance metrics from a VectorBT Portfolio.
All values are rounded and formatted for display.
"""

import numpy as np
import pandas as pd
import vectorbt as vbt


def compute_metrics(portfolio: vbt.Portfolio) -> dict:
    """
    Computes an enriched set of performance metrics from a VectorBT portfolio.

    Returns a flat dictionary of display-ready metrics including:
    - Core: Total Return, Total Trades, Win Rate
    - Risk-Adjusted: Sharpe Ratio, Sortino Ratio, Calmar Ratio
    - Risk: Max Drawdown, Max Drawdown Duration (days)
    - Trade Quality: Profit Factor, Avg Win, Avg Loss
    """
    results = {}

    try:
        # --- Core metrics ---
        total_return = portfolio.total_return()
        results["Total Return (%)"] = round(float(total_return) * 100, 2) if not np.isnan(total_return) else 0.0

        total_trades = portfolio.trades.count()
        results["Total Trades"] = int(total_trades)

        if total_trades > 0:
            win_rate = portfolio.trades.win_rate()
            results["Win Rate (%)"] = round(float(win_rate) * 100, 2) if not np.isnan(win_rate) else 0.0
        else:
            results["Win Rate (%)"] = 0.0

        # --- Sharpe Ratio (annualised, risk-free=0) ---
        try:
            sharpe = portfolio.sharpe_ratio()
            results["Sharpe Ratio"] = round(float(sharpe), 3) if not np.isnan(sharpe) else "N/A"
        except Exception:
            results["Sharpe Ratio"] = "N/A"

        # --- Sortino Ratio (annualised, risk-free=0) ---
        try:
            daily_returns = portfolio.returns()
            negative_returns = daily_returns[daily_returns < 0]
            if len(negative_returns) > 1:
                downside_std = float(np.std(negative_returns, ddof=1))
                mean_return = float(daily_returns.mean())
                sortino = (mean_return / downside_std) * np.sqrt(252) if downside_std > 0 else np.nan
                results["Sortino Ratio"] = round(sortino, 3) if not np.isnan(sortino) else "N/A"
            else:
                results["Sortino Ratio"] = "N/A"
        except Exception:
            results["Sortino Ratio"] = "N/A"

        # --- Calmar Ratio ---
        try:
            annualized_return = (1 + total_return) ** (252 / max(len(portfolio.value()), 1)) - 1
            max_dd = abs(float(portfolio.max_drawdown()))
            calmar = annualized_return / max_dd if max_dd > 0 else np.nan
            results["Calmar Ratio"] = round(calmar, 3) if not np.isnan(calmar) else "N/A"
        except Exception:
            results["Calmar Ratio"] = "N/A"

        # --- Max Drawdown ---
        try:
            max_dd = portfolio.max_drawdown()
            results["Max Drawdown (%)"] = round(float(max_dd) * 100, 2) if not np.isnan(max_dd) else 0.0
        except Exception:
            results["Max Drawdown (%)"] = 0.0

        # --- Max Drawdown Duration ---
        try:
            equity = portfolio.value()
            rolling_max = equity.cummax()
            in_drawdown = equity < rolling_max
            # Group consecutive drawdown periods
            drawdown_streaks = in_drawdown.astype(int).groupby(
                (~in_drawdown).cumsum()
            ).sum()
            max_dd_duration = int(drawdown_streaks.max()) if len(drawdown_streaks) > 0 else 0
            results["Max Drawdown Duration (days)"] = max_dd_duration
        except Exception:
            results["Max Drawdown Duration (days)"] = "N/A"

        # --- Profit Factor ---
        try:
            if total_trades > 0:
                trades_records = portfolio.trades.records_readable
                if not trades_records.empty and "PnL" in trades_records.columns:
                    gross_profit = trades_records[trades_records["PnL"] > 0]["PnL"].sum()
                    gross_loss = abs(trades_records[trades_records["PnL"] < 0]["PnL"].sum())
                    pf = gross_profit / gross_loss if gross_loss > 0 else np.nan
                    results["Profit Factor"] = round(float(pf), 3) if not np.isnan(pf) else "∞ (no losses)"
                else:
                    results["Profit Factor"] = "N/A"
            else:
                results["Profit Factor"] = "N/A"
        except Exception:
            results["Profit Factor"] = "N/A"

        # --- Avg Win / Avg Loss ---
        try:
            if total_trades > 0:
                trades_records = portfolio.trades.records_readable
                if not trades_records.empty and "PnL" in trades_records.columns:
                    wins = trades_records[trades_records["PnL"] > 0]["PnL"]
                    losses = trades_records[trades_records["PnL"] < 0]["PnL"]
                    results["Avg Win (£)"] = round(float(wins.mean()), 2) if len(wins) > 0 else 0.0
                    results["Avg Loss (£)"] = round(float(losses.mean()), 2) if len(losses) > 0 else 0.0
                else:
                    results["Avg Win (£)"] = "N/A"
                    results["Avg Loss (£)"] = "N/A"
            else:
                results["Avg Win (£)"] = "N/A"
                results["Avg Loss (£)"] = "N/A"
        except Exception:
            results["Avg Win (£)"] = "N/A"
            results["Avg Loss (£)"] = "N/A"

    except Exception as e:
        results["Error"] = str(e)

    return results
