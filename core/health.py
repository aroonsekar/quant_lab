"""
core/health.py
Technical strategy parameter health checks.
Validates that the strategy configuration is sensible before running a backtest.
"""

import pandas as pd
import numpy as np
from dataclasses import dataclass
from typing import Literal

from models.strategy import StrategySchema

CheckStatus = Literal["pass", "warn", "fail", "info"]


@dataclass
class HealthCheck:
    name: str
    status: CheckStatus
    message: str
    detail: str = ""


def run_health_checks(schema: StrategySchema, price_data: pd.DataFrame | None = None) -> list[HealthCheck]:
    """
    Runs parameter and data health checks for a strategy.
    Returns a list of HealthCheck results with plain-English explanations.
    """
    checks: list[HealthCheck] = []
    params = schema.strategy_params
    indicator = params.indicator

    # ── Data Volume ──────────────────────────────────────────────────────────
    if price_data is not None:
        n = len(price_data)
        if n < 30:
            checks.append(HealthCheck("Data Volume", "fail",
                f"Only {n} data points available.",
                "Most indicators need at least 30 bars. Try a longer time period."))
        elif n < 100:
            checks.append(HealthCheck("Data Volume", "warn",
                f"{n} data points — short history.",
                "Fewer points = fewer signals and less reliable statistics. Consider 2–5 years."))
        else:
            checks.append(HealthCheck("Data Volume", "pass", f"{n} data points loaded."))

    # ── Indicator-specific checks ─────────────────────────────────────────────
    if indicator == "RSI":
        gap = params.sell_threshold - params.buy_threshold
        if gap < 20:
            checks.append(HealthCheck("RSI Threshold Gap", "fail",
                f"Only {gap}pt gap (buy={params.buy_threshold}, sell={params.sell_threshold}).",
                "Too narrow — the strategy will fire constantly and whipsaw. "
                "Aim for at least 30 points (e.g., buy<30, sell>70)."))
        elif gap < 30:
            checks.append(HealthCheck("RSI Threshold Gap", "warn",
                f"{gap}pt gap between thresholds.",
                "Borderline — consider widening to 35–40 points for cleaner signals."))
        else:
            checks.append(HealthCheck("RSI Threshold Gap", "pass",
                f"Good {gap}pt gap (buy<{params.buy_threshold}, sell>{params.sell_threshold})."))

        if price_data is not None:
            _check_signal_count(checks, schema, price_data)

    elif indicator == "SMA_CROSSOVER":
        ratio = params.slow_window / params.fast_window
        if ratio < 2.0:
            checks.append(HealthCheck("MA Window Ratio", "warn",
                f"Fast ({params.fast_window}) and slow ({params.slow_window}) windows are close.",
                "A ratio of at least 2:1 is recommended for clean crossover signals (e.g., 10/50 or 20/100)."))
        else:
            checks.append(HealthCheck("MA Window Ratio", "pass",
                f"Good ratio — fast {params.fast_window} / slow {params.slow_window}."))

        if price_data is not None:
            _check_signal_count(checks, schema, price_data)

    elif indicator == "BOLLINGER_BANDS":
        if params.std_dev < 1.5:
            checks.append(HealthCheck("Band Width", "warn",
                f"Std Dev of {params.std_dev} creates very tight bands.",
                "Tight bands generate many false signals. The industry standard is 2.0σ."))
        elif params.std_dev > 3.5:
            checks.append(HealthCheck("Band Width", "warn",
                f"Std Dev of {params.std_dev} creates very wide bands.",
                "Very wide bands generate almost no signals. You may rarely trade."))
        else:
            checks.append(HealthCheck("Band Width", "pass",
                f"Std Dev of {params.std_dev} is appropriate."))

    elif indicator == "MACD":
        if params.fast_period >= params.slow_period:
            checks.append(HealthCheck("MACD Periods", "fail",
                "Fast period must be less than slow period.",
                "This is a configuration error — MACD cannot compute with these values."))
        else:
            checks.append(HealthCheck("MACD Periods", "pass",
                f"Fast ({params.fast_period}) < Slow ({params.slow_period}) ✓"))

    elif indicator == "ATR_TRAILING":
        if params.multiplier < 1.5:
            checks.append(HealthCheck("ATR Multiplier", "warn",
                f"Multiplier of {params.multiplier} is very tight.",
                "A very small multiplier will trigger the trailing stop from normal daily noise. "
                "Consider 2.5–3.5 as a starting point."))
        else:
            checks.append(HealthCheck("ATR Multiplier", "pass",
                f"ATR multiplier of {params.multiplier} looks reasonable."))

    # ── Risk Parameter checks ─────────────────────────────────────────────────
    sl = schema.stop_loss_pct
    tp = schema.take_profit_pct

    if sl < 2.0:
        checks.append(HealthCheck("Stop Loss Too Tight", "warn",
            f"Stop loss of {sl}% may be too tight.",
            "Most stocks move 1–2% on a normal day. A very tight stop may exit from routine noise, "
            "not a real adverse move. Consider 3–5% minimum."))
    elif sl > 15.0:
        checks.append(HealthCheck("Stop Loss Too Wide", "warn",
            f"Stop loss of {sl}% is very wide.",
            "A wide stop limits your protection. Consider tightening to 8–10% maximum."))
    else:
        checks.append(HealthCheck("Stop Loss", "pass", f"Stop loss of {sl}% is in a sensible range."))

    if tp < sl:
        checks.append(HealthCheck("Risk/Reward Ratio", "warn",
            f"Take Profit ({tp}%) < Stop Loss ({sl}%) — you risk more than you aim to gain.",
            "A good minimum is 1.5:1 (e.g., SL=4%, TP=6%). "
            "Strategies with poor R/R need a very high win rate just to break even."))
    else:
        rr = tp / sl
        checks.append(HealthCheck("Risk/Reward Ratio", "pass",
            f"R/R of {rr:.1f}:1 — you aim to gain {rr:.1f}x what you risk."))

    return checks


def _check_signal_count(checks: list, schema: StrategySchema, price_data: pd.DataFrame):
    """Estimates the number of entry signals and flags if too few or too many."""
    try:
        from core.engine import _generate_signals
        entries, _ = _generate_signals(price_data["Close"], schema.strategy_params)
        n_entries = int(entries.sum())
        if n_entries == 0:
            checks.append(HealthCheck("Expected Signals", "fail",
                "No buy signals generated with current parameters.",
                "Your thresholds may be too extreme. Loosen them to generate at least a few trades."))
        elif n_entries < 3:
            checks.append(HealthCheck("Expected Signals", "warn",
                f"Only {n_entries} buy signal(s) over the selected period.",
                "Very few trades = statistically unreliable results. "
                "Consider a longer period or slightly looser parameters."))
        elif n_entries > 50:
            checks.append(HealthCheck("Expected Signals", "warn",
                f"{n_entries} buy signals — strategy is very active.",
                "High trade frequency increases the impact of transaction costs "
                "and may indicate overfitting to short-term noise."))
        else:
            checks.append(HealthCheck("Expected Signals", "pass",
                f"~{n_entries} buy signals expected over the period."))
    except Exception:
        pass
