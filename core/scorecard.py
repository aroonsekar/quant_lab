"""
core/scorecard.py
Computes a composite A–F strategy score from backtest metrics.
"""

import numpy as np

GRADE_THRESHOLDS = [
    (88, "A+"), (80, "A"), (72, "A-"),
    (65, "B+"), (57, "B"), (50, "B-"),
    (43, "C+"), (36, "C"), (28, "C-"),
    (18, "D"), (0, "F"),
]

VERDICTS = {
    "A": "🏆 Excellent strategy. Strong returns with solid risk control. Consider the Walk-Forward tab to validate out-of-sample.",
    "B": "✅ Solid strategy. Positive results — use the Optimizer to squeeze out more performance.",
    "C": "⚠️ Mediocre results. Works sometimes but inconsistently. Try Walk-Forward to find the weak spots.",
    "D": "❌ Poor performance. Consider changing the indicator or applying this strategy to a different stock.",
    "F": "🚫 The strategy lost money or barely traded. Revisit your parameters or choose a different approach entirely.",
}


def _to_grade(score: float) -> str:
    for threshold, grade in GRADE_THRESHOLDS:
        if score >= threshold:
            return grade
    return "F"


def compute_scorecard(metrics: dict) -> dict:
    """
    Converts a metrics dict into a scorecard with component scores and a letter grade.
    Returns a dict with keys: grade, overall_score, component_scores, verdict.
    """
    scores: dict[str, float] = {}

    # 1. Return Quality (35% weight)
    ret = metrics.get("Total Return (%)", 0) or 0
    if ret >= 25:   scores["Return Quality"] = 100
    elif ret >= 15: scores["Return Quality"] = 85
    elif ret >= 8:  scores["Return Quality"] = 70
    elif ret >= 3:  scores["Return Quality"] = 55
    elif ret >= 0:  scores["Return Quality"] = 40
    elif ret >= -5: scores["Return Quality"] = 20
    else:           scores["Return Quality"] = 5

    # 2. Risk Management (30% weight) — lower drawdown = higher score
    dd = abs(metrics.get("Max Drawdown (%)", 0) or 0)
    scores["Risk Management"] = max(0.0, min(100.0, 100.0 - dd * 2.5))

    # 3. Trade Consistency (20% weight) — win rate + profit factor
    wr = metrics.get("Win Rate (%)", 0) or 0
    pf_raw = metrics.get("Profit Factor", None)
    pf = pf_raw if isinstance(pf_raw, (int, float)) else 1.0
    pf_score = min(100.0, pf / 3.0 * 100.0)
    scores["Trade Consistency"] = (wr + pf_score) / 2.0

    # 4. Risk-Adjusted Quality (15% weight) — Sharpe / Sortino
    sh = metrics.get("Sharpe Ratio", None)
    so = metrics.get("Sortino Ratio", None)
    sh_val = sh if isinstance(sh, (int, float)) else 0.0
    so_val = so if isinstance(so, (int, float)) else 0.0
    raw_raq = ((sh_val + so_val) / 2.0) * 35.0 + 50.0
    scores["Risk-Adjusted Quality"] = max(0.0, min(100.0, raw_raq))

    weights = {
        "Return Quality":       0.35,
        "Risk Management":      0.30,
        "Trade Consistency":    0.20,
        "Risk-Adjusted Quality": 0.15,
    }
    overall = sum(scores[k] * weights[k] for k in weights)
    grade = _to_grade(overall)
    verdict = VERDICTS.get(grade[0], "Review your strategy parameters.")

    return {
        "grade": grade,
        "overall_score": round(overall, 1),
        "component_scores": scores,
        "verdict": verdict,
    }
