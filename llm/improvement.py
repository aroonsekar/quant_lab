"""
llm/improvement.py
Generates structured, one-click-actionable improvement suggestions from backtest results.
"""

import os
import json
from dotenv import load_dotenv
from groq import Groq
from models.strategy import StrategySchema

load_dotenv()

_api_key = os.getenv("GROQ_API_KEY")
_client = Groq(api_key=_api_key) if _api_key and _api_key != "your_groq_api_key_here" else None


def suggest_improvements(schema: StrategySchema, metrics: dict) -> list[dict]:
    """
    Returns a list of 2 structured improvement suggestions.
    Each suggestion is a dict with keys:
      - title:       short description of the fix
      - explanation: one sentence WHY this helps
      - param_key:   exact attribute name to change
      - old_value:   current value (number)
      - new_value:   suggested new value (number)
      - target:      "strategy_params" | "schema"
    """
    if _client is None:
        return []

    current_params = schema.strategy_params.model_dump()
    indicator = schema.strategy_params.indicator
    metrics_str = "\n".join(
        f"- {k}: {v}" for k, v in metrics.items() if v not in ("N/A", None)
    )

    system_prompt = """You are a quantitative trading consultant.
Suggest exactly 2 concrete parameter tweaks to improve the strategy.

Return a JSON object with key "suggestions" containing an array of 2 objects.
Each object MUST have these exact keys:
  "title"       : short name for the fix (max 8 words)
  "explanation" : one plain-English sentence explaining WHY this helps
  "param_key"   : the exact parameter field name to change
  "old_value"   : the current numeric value
  "new_value"   : your suggested numeric value
  "target"      : "strategy_params" OR "schema" (for stop_loss_pct / take_profit_pct)

Only suggest changes to fields that already exist in the parameters.
Return ONLY the JSON object."""

    prompt = f"""Asset: {schema.ticker}
Indicator: {indicator}
Current Parameters: {json.dumps(current_params)}
Stop Loss: {schema.stop_loss_pct}%
Take Profit: {schema.take_profit_pct}%

Backtest Results:
{metrics_str}

Suggest 2 specific improvements."""

    try:
        response = _client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            model="llama-3.3-70b-versatile",
            response_format={"type": "json_object"},
            temperature=0.2,
        )
        parsed = json.loads(response.choices[0].message.content)
        # Accept both {"suggestions": [...]} and bare list
        if isinstance(parsed, list):
            return parsed[:2]
        for v in parsed.values():
            if isinstance(v, list):
                return v[:2]
        return []
    except Exception:
        return []
