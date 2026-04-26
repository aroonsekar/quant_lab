"""
core/fundamentals.py
Fetches stock fundamentals and applies rule-based health checks.
Rules are designed to be understandable by beginners.
"""

import yfinance as yf
import streamlit as st
from dataclasses import dataclass, field
from typing import Literal

CheckStatus = Literal["pass", "warn", "fail", "info"]


@dataclass
class FundamentalCheck:
    name: str
    status: CheckStatus
    value: str
    explanation: str


def _safe_float(val) -> float | None:
    """Safely casts a yfinance value to float. Returns None if not possible."""
    if val is None:
        return None
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


@st.cache_data(ttl=600, show_spinner=False)
def fetch_fundamentals(ticker: str) -> dict:
    """Fetches raw fundamental info dict from yfinance."""
    try:
        data = yf.Ticker(ticker).info or {}
        # Ensure all numeric fields are actually numeric before caching
        numeric_keys = [
            "trailingPE", "forwardPE", "debtToEquity", "currentRatio",
            "profitMargins", "revenueGrowth", "returnOnEquity",
        ]
        for k in numeric_keys:
            if k in data:
                try:
                    data[k] = float(data[k])
                except (TypeError, ValueError):
                    data[k] = None
        return data
    except Exception:
        return {}


def analyse_fundamentals(ticker: str) -> list[FundamentalCheck]:
    """
    Applies rule-based fundamental checks on a ticker.
    Each check explains *why* a metric matters in plain English.
    """
    info = fetch_fundamentals(ticker)
    checks: list[FundamentalCheck] = []

    if not info or info.get("regularMarketPrice") is None:
        checks.append(FundamentalCheck(
            "Fundamental Data", "info", "N/A",
            "Fundamental data unavailable for this ticker (common for ETFs or indices). "
            "Technical checks still apply."
        ))
        return checks

    # 1. P/E Ratio
    pe = _safe_float(info.get("trailingPE"))
    if pe is not None:
        if pe < 0:
            checks.append(FundamentalCheck(
                "P/E Ratio", "fail", f"{pe:.1f}",
                "⚠️ Negative P/E means the company is losing money. A stock in fundamental decline "
                "may keep falling regardless of technical signals — adds significant risk to any strategy."
            ))
        elif pe > 60:
            checks.append(FundamentalCheck(
                "P/E Ratio", "warn", f"{pe:.1f}",
                f"High P/E ({pe:.0f}x) means investors expect strong future growth. "
                "If growth disappoints, the stock can drop sharply — momentum strategies carry extra risk."
            ))
        else:
            checks.append(FundamentalCheck(
                "P/E Ratio", "pass", f"{pe:.1f}",
                f"P/E of {pe:.0f}x is reasonable. No major valuation red flag."
            ))
    else:
        checks.append(FundamentalCheck("P/E Ratio", "info", "N/A",
                                        "P/E not available (pre-revenue company or ETF)."))

    # 2. Debt-to-Equity
    de = _safe_float(info.get("debtToEquity"))
    if de is not None:
        if de > 200:
            checks.append(FundamentalCheck(
                "Debt/Equity", "fail", f"{de:.0f}%",
                f"Very high debt ({de:.0f}% of equity). If rates rise or revenue falls, "
                "the company may struggle — the stock could fall sharply without warning."
            ))
        elif de > 100:
            checks.append(FundamentalCheck(
                "Debt/Equity", "warn", f"{de:.0f}%",
                f"Moderate leverage ({de:.0f}%). Acceptable for utilities or telecoms, "
                "but adds sensitivity to interest rate moves."
            ))
        else:
            checks.append(FundamentalCheck(
                "Debt/Equity", "pass", f"{de:.0f}%",
                "Low debt relative to equity. Healthy balance sheet."
            ))

    # 3. Current Ratio (Liquidity)
    cr = _safe_float(info.get("currentRatio"))
    if cr is not None:
        if cr < 1.0:
            checks.append(FundamentalCheck(
                "Liquidity (Current Ratio)", "fail", f"{cr:.2f}",
                f"Current ratio < 1.0 means more short-term debts than assets. "
                "Liquidity risk — the stock may sell off suddenly if cash becomes tight."
            ))
        elif cr < 1.5:
            checks.append(FundamentalCheck(
                "Liquidity (Current Ratio)", "warn", f"{cr:.2f}",
                "Liquidity is tight but manageable. Keep an eye on earnings reports."
            ))
        else:
            checks.append(FundamentalCheck(
                "Liquidity (Current Ratio)", "pass", f"{cr:.2f}",
                "Healthy liquidity. Company can cover short-term obligations comfortably."
            ))

    # 4. Profit Margin
    pm = _safe_float(info.get("profitMargins"))
    if pm is not None:
        pm_pct = pm * 100
        if pm < 0:
            checks.append(FundamentalCheck(
                "Profit Margin", "fail", f"{pm_pct:.1f}%",
                f"The company is losing money (margin: {pm_pct:.1f}%). "
                "Technical strategies work best on fundamentally healthy businesses — "
                "a loss-making company has no natural price floor."
            ))
        elif pm < 0.05:
            checks.append(FundamentalCheck(
                "Profit Margin", "warn", f"{pm_pct:.1f}%",
                f"Very thin margin ({pm_pct:.1f}%). Highly vulnerable to cost shocks or economic downturns."
            ))
        else:
            checks.append(FundamentalCheck(
                "Profit Margin", "pass", f"{pm_pct:.1f}%",
                f"Healthy profit margin of {pm_pct:.1f}%. The business generates real profit."
            ))

    # 5. Revenue Growth
    rg = _safe_float(info.get("revenueGrowth"))
    if rg is not None:
        rg_pct = rg * 100
        if rg < -0.10:
            checks.append(FundamentalCheck(
                "Revenue Growth", "fail", f"{rg_pct:.1f}% YoY",
                f"Revenue shrinking significantly ({rg_pct:.1f}% YoY). "
                "A declining business is harder to trade — bounces may not hold."
            ))
        elif rg < 0:
            checks.append(FundamentalCheck(
                "Revenue Growth", "warn", f"{rg_pct:.1f}% YoY",
                "Slight revenue decline. Mean-reversion strategies carry extra risk on a declining business."
            ))
        else:
            checks.append(FundamentalCheck(
                "Revenue Growth", "pass", f"{rg_pct:.1f}% YoY",
                f"Revenue growing at {rg_pct:.1f}% YoY — positive fundamental backdrop."
            ))

    # 6. Return on Equity
    roe = _safe_float(info.get("returnOnEquity"))
    if roe is not None:
        roe_pct = roe * 100
        if roe < 0:
            checks.append(FundamentalCheck(
                "Return on Equity (ROE)", "warn", f"{roe_pct:.1f}%",
                f"Negative ROE ({roe_pct:.1f}%) — management is not generating returns on invested capital. "
                "Short-term rallies may not be sustainable."
            ))
        elif roe < 5:
            checks.append(FundamentalCheck(
                "Return on Equity (ROE)", "warn", f"{roe_pct:.1f}%",
                "Low ROE. Poor capital efficiency — there may be better stocks to apply this strategy to."
            ))
        else:
            checks.append(FundamentalCheck(
                "Return on Equity (ROE)", "pass", f"{roe_pct:.1f}%",
                f"Solid ROE of {roe_pct:.1f}%. Management generating good returns."
            ))

    return checks
