"""
llm/client.py
Groq LLM integration for strategy generation and backtest analysis.
"""

import os
from dotenv import load_dotenv
from groq import Groq
from models.strategy import StrategySchema

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
if not api_key or api_key == "your_groq_api_key_here":
    import warnings
    warnings.warn(
        "GROQ_API_KEY is missing or not set. AI features (strategy generation, analysis) will be disabled.",
        stacklevel=2,
    )
    client = None
else:
    client = Groq(api_key=api_key)


def generate_strategy(prompt: str) -> StrategySchema:
    """
    Translates a natural language trading concept into a strictly validated StrategySchema payload.
    Supports RSI, SMA_CROSSOVER, BOLLINGER_BANDS, MACD, and ATR_TRAILING indicators.
    """
    schema_def = StrategySchema.model_json_schema()

    system_prompt = f"""
    You are an elite quantitative trading strategy engineer.
    Translate the user's natural language request into a strict JSON payload.
    You must output ONLY valid JSON matching the following Pydantic schema structure.

    Schema definition:
    {schema_def}

    Available indicator types (use exactly as shown in the 'indicator' field):
    - "RSI"                → period, buy_threshold, sell_threshold
    - "SMA_CROSSOVER"      → fast_window, slow_window  (fast MUST be < slow)
    - "BOLLINGER_BANDS"    → period, std_dev
    - "MACD"               → fast_period, slow_period, signal_period  (fast MUST be < slow)
    - "ATR_TRAILING"       → period, multiplier, ma_window

    Rules:
    1. Return only the JSON object — no markdown, no explanation.
    2. 'indicator' must exactly match one of the Literal values above.
    3. If the user gives a ticker without an exchange suffix, infer sensibly (e.g., BP → BP.L for London).
    4. Apply sensible defaults for any unspecified parameters.
    """

    if client is None:
        raise RuntimeError("AI features require a GROQ_API_KEY. Add it to your .env file and restart the app.")
    try:
        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            model="llama-3.3-70b-versatile",
            response_format={"type": "json_object"},
            temperature=0.0,
        )
        raw_json = response.choices[0].message.content
        return StrategySchema.model_validate_json(raw_json)
    except Exception as e:
        raise RuntimeError(f"Strategy generation or validation failed: {str(e)}")


def analyze_backtest(schema: StrategySchema, metrics: dict) -> str:
    """
    Feeds the backtest results back to the LLM.
    Returns a plain-English analysis with actionable parameter suggestions.
    """
    system_prompt = """
    You are an elite quantitative trading researcher reviewing a backtest.
    Your audience is someone who understands basic trading concepts but is new to algorithmic trading.

    Structure your response in two strict sections (use markdown headers):
    ## The Reality Check
    Explain what the metrics mean in plain English. Be specific about why the strategy behaved
    this way given the parameters (e.g. a low Win Rate with a high Profit Factor means big wins,
    many small losses). Mention the Sharpe / Sortino if they are unusual.

    ## The Next Iteration
    Suggest exactly 2 specific, mathematical parameter tweaks — with the exact new values.
    Explain in one sentence WHY each change should improve performance.

    Keep it analytical, concise, and jargon-free.
    """

    metrics_str = "\n".join(
        f"- {k}: {v}" for k, v in metrics.items() if v != "N/A" and v is not None
    )

    prompt = f"""
    Asset: {schema.ticker}
    Strategy: {schema.strategy_params.indicator}
    Parameters: {schema.strategy_params.model_dump_json()}
    Risk: Stop Loss {schema.stop_loss_pct}% | Take Profit {schema.take_profit_pct}%

    Backtest Results:
    {metrics_str}
    """

    if client is None:
        raise RuntimeError("AI features require a GROQ_API_KEY. Add it to your .env file and restart the app.")
    try:
        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.3,
        )
        return response.choices[0].message.content
    except Exception as e:
        raise RuntimeError(f"Analysis generation failed: {str(e)}")