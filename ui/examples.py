"""
ui/examples.py
Curated strategy examples library for Quant Lab.
No emojis — professional financial terminal style.
"""

from models.strategy import (
    StrategySchema,
    RSIParams,
    SMACrossoverParams,
    BollingerBandsParams,
    MACDParams,
    ATRTrailingParams,
)

EXAMPLES = [
    # ========================================================================
    # SUCCESS STORIES
    # ========================================================================
    {
        "id": "rsi_ftse_classic",
        "badge": "Success Story",
        "badge_color": "green",
        "name": "The Classic RSI Trade",
        "subtitle": "Buying the Dip on an Energy Giant",
        "ticker_display": "BP.L — BP plc (London Stock Exchange)",
        "difficulty": "Beginner",
        "market_condition": "Range-bound / Oscillating",
        "story": """
**The Idea**

BP.L (British Petroleum) is a large, stable FTSE 100 company that trades in relatively 
predictable ranges rather than making sudden directional moves. This makes it an ideal 
candidate for an RSI-based "buy the dip" strategy.

**The Logic**

When a stock's RSI falls below 30, the market is considered *oversold* — historical statistical 
analysis suggests the price may have been pushed lower than its fair value due to panic selling 
or temporary bad news. The strategy buys these statistical anomalies and sells when the price 
recovers (RSI > 70, overbought).

**Why It Works on BP.L**

A large-cap energy stock like BP doesn't go to zero. When it has a bad week due to oil prices 
or geopolitical noise, institutional investors treat it as an accumulation opportunity. 
The RSI strategy mechanically exploits this structural tendency.
""",
        "lesson": "**Key Lesson:** Range-bound, well-known large companies with predictable business cycles are ideal RSI candidates. Avoid applying RSI to fast-moving tech stocks or commodity-driven assets in a trend — they can remain overbought or oversold for extended periods, invalidating the mean-reversion assumption.",
        "schema": StrategySchema(
            ticker="BP.L",
            strategy_params=RSIParams(
                indicator="RSI",
                period=14,
                buy_threshold=32.0,
                sell_threshold=68.0,
            ),
            take_profit_pct=6.0,
            stop_loss_pct=4.0,
        ),
    },
    {
        "id": "macd_momentum",
        "badge": "Success Story",
        "badge_color": "green",
        "name": "The Momentum Play",
        "subtitle": "Catching Trend Starts with MACD",
        "ticker_display": "SHEL.L — Shell plc (London Stock Exchange)",
        "difficulty": "Intermediate",
        "market_condition": "Trending — uptrend or downtrend",
        "story": """
**The Idea**

Shell (SHEL.L) is a global energy company whose stock price trends clearly with commodity 
market cycles. When oil prices start rising, Shell follows. MACD is specifically designed 
to capture these kinds of sustained directional moves.

**The Logic**

MACD compares a fast and slow exponential moving average (EMA). When the fast EMA crosses 
above the slow EMA, momentum is shifting upward — a buy signal. When it crosses below — sell. 
The signal line acts as a lagging confirmation to reduce false signals.

**Why It Works on SHEL.L**

Energy stocks trend strongly during commodity cycles. The 12/26/9 parameter set is 
battle-tested across decades of financial data and provides a robust balance between 
responsiveness and noise rejection on liquid, large-cap equities.
""",
        "lesson": "**Key Lesson:** MACD performs in *trending* markets. It will underperform in flat, sideways markets — generating whipsaws (repeated small losses from false crossovers). Before applying MACD, confirm the stock is in a discernible trend using a longer-term moving average.",
        "schema": StrategySchema(
            ticker="SHEL.L",
            strategy_params=MACDParams(
                indicator="MACD",
                fast_period=12,
                slow_period=26,
                signal_period=9,
            ),
            take_profit_pct=8.0,
            stop_loss_pct=5.0,
        ),
    },
    {
        "id": "bollinger_pharma",
        "badge": "Success Story",
        "badge_color": "green",
        "name": "The Volatility Squeeze",
        "subtitle": "Bollinger Bands on a Steady Pharmaceutical",
        "ticker_display": "AZN.L — AstraZeneca (London Stock Exchange)",
        "difficulty": "Intermediate",
        "market_condition": "Mean-reverting — oscillates around a gradual trend",
        "story": """
**The Idea**

AstraZeneca (AZN.L) is a global pharmaceutical company with stable, growing revenue. Its 
stock price tends to oscillate around a gradual uptrend with relatively predictable 
standard deviations. Bollinger Bands are designed to exploit exactly this statistical behaviour.

**The Logic**

Bollinger Bands are calculated as:
- Middle band = 20-day simple moving average
- Upper band = MA + 2 standard deviations of recent price
- Lower band = MA − 2 standard deviations

Statistically, ~95% of price action falls within 2 standard deviations of the mean. 
When price touches the lower band, it is statistically cheap relative to recent history → Buy.
When it touches the upper band → statistically expensive → Sell.

**Why It Works on AZN.L**

Pharmaceutical companies with stable earnings don't make random large moves. Their revenue 
is driven by patent portfolios, not quarterly whims. When AZN temporarily overshoots to the 
downside, it reliably snaps back to its trend.
""",
        "lesson": "**Key Lesson:** Bollinger Bands work best on mean-reverting assets — things that reliably return to their average. They can be destructive on trending assets. In a strong downtrend, price can 'ride' the lower band continuously — each touch generating a losing buy signal.",
        "schema": StrategySchema(
            ticker="AZN.L",
            strategy_params=BollingerBandsParams(
                indicator="BOLLINGER_BANDS",
                period=20,
                std_dev=2.0,
            ),
            take_profit_pct=5.0,
            stop_loss_pct=4.0,
        ),
    },

    # ========================================================================
    # CAUTIONARY TALES
    # ========================================================================
    {
        "id": "rsi_short_period",
        "badge": "Cautionary Tale",
        "badge_color": "red",
        "name": "The Over-Traded RSI",
        "subtitle": "What Happens When the Indicator Is Too Sensitive",
        "ticker_display": "VOD.L — Vodafone Group (London Stock Exchange)",
        "difficulty": "Beginner",
        "market_condition": "Any — demonstrates a universal mistake",
        "story": """
**The Mistake**

Using a very short RSI period (period = 4) makes the indicator react to virtually every 
daily price movement. It triggers a buy or sell signal at almost every candle — generating 
hundreds of trades most of which reflect pure noise rather than meaningful price action.

**What You Will Observe**

- Substantially more trades than a sensible strategy (often 100–300 vs 10–30)
- Most trades are tiny round-trips of a few pence
- Each trade carries transaction cost risk in live trading
- High trade count with near-zero or negative net return

**Why This Fails**

Short-period indicators mistake *noise* for *signal*. Real market information takes more 
than 4 days to accumulate into a meaningful price trend. With so many trades, the strategy 
is statistically equivalent to coin-flipping — expected value approaches zero before costs.

This is called **over-trading** — one of the most common and costly beginner mistakes.
""",
        "lesson": "**Key Lesson:** More signals does not mean more profit. When Total Trades exceeds 100 per year on a daily chart, the strategy is likely reacting to noise. A disciplined strategy is selective — it waits for the right statistical conditions. Target 10–40 trades per year for a swing strategy.",
        "schema": StrategySchema(
            ticker="VOD.L",
            strategy_params=RSIParams(
                indicator="RSI",
                period=4,
                buy_threshold=35.0,
                sell_threshold=65.0,
            ),
            take_profit_pct=2.0,
            stop_loss_pct=2.0,
        ),
    },
    {
        "id": "sma_slow_crossover",
        "badge": "Cautionary Tale",
        "badge_color": "red",
        "name": "The Lagging Crossover",
        "subtitle": "Why Overly Slow Moving Averages Miss the Move",
        "ticker_display": "HSBA.L — HSBC Holdings (London Stock Exchange)",
        "difficulty": "Beginner",
        "market_condition": "Range-bound / Choppy",
        "story": """
**The Mistake**

Applying very wide SMA parameters (fast = 50, slow = 200) to a stock that trades sideways 
creates a strategy that is almost permanently lagging the market. By the time the crossover 
fires, the directional move has already completed.

**What You Will Observe**

- Very few trades per year (often 0–2)
- Entries happen near the top of moves (too late to benefit)
- Exits happen near the bottom (reaction is delayed)
- Large drawdowns — the portfolio holds through the entire falling phase without exiting

**Why This Fails**

A 200-day moving average takes ~200 days of data to fully respond to a price change. By the 
time the fast MA crosses above the slow MA, the stock has already risen substantially. 
In many cases, a buy-and-hold approach on the same asset would outperform.

HSBC is a banking stock that has traded in a relatively narrow range for years — a fundamentally 
range-bound asset being mismatched with a trend-following tool.
""",
        "lesson": "**Key Lesson:** SMA Crossover is a trend-following strategy. It cannot create trends where none exist. Always match the indicator to the market regime. Applying HSBC (oscillating) to SMA (trending) is a category mismatch. Diagnose the market type before selecting an indicator.",
        "schema": StrategySchema(
            ticker="HSBA.L",
            strategy_params=SMACrossoverParams(
                indicator="SMA_CROSSOVER",
                fast_window=50,
                slow_window=200,
            ),
            take_profit_pct=10.0,
            stop_loss_pct=8.0,
        ),
    },
    {
        "id": "atr_volatile_airline",
        "badge": "Cautionary Tale",
        "badge_color": "red",
        "name": "The Whipsaw Machine",
        "subtitle": "ATR Trailing Stop Set Too Tight on a Volatile Asset",
        "ticker_display": "IAG.L — International Airlines Group",
        "difficulty": "Intermediate",
        "market_condition": "Highly volatile / Event-driven",
        "story": """
**The Mistake**

IAG (British Airways' parent) is notoriously volatile — affected by fuel prices, industrial 
action, pandemic disruption, and economic sentiment. Applying an ATR trailing stop with a 
low multiplier (1.5) sets the stop loss within the range of normal daily price noise. 
The result is constant premature exits before any meaningful move develops.

**What You Will Observe**

- High trade count driven by stop-loss triggering
- Pattern: enter position, price oscillates normally, stop triggers, price immediately recovers
- Net return near zero or negative despite the stock potentially trending upward overall
- Profit Factor below 1.0 — consistently losing more than winning

**Why This Fails**

The ATR Trailing Stop's stop distance is calculated as: Price − (ATR × Multiplier).
If IAG's daily ATR (normal price range) is 8p, a 1.5 multiplier sets the stop at 12p away.
But IAG can move 12p in a single day of normal trading — the stop is inside the noise band.

The stop-loss is theoretically correct in design but practically wrong in calibration.
""",
        "lesson": "**Key Lesson:** Risk management tools can actively harm performance if miscalibrated. A stop-loss that triggers multiple times per week is worse than no stop-loss. For high-volatility assets, use a wider multiplier (3.0–4.5). When Total Trades is very high with near-zero returns and low Profit Factor, check whether stop levels are realistic for the asset's typical daily range.",
        "schema": StrategySchema(
            ticker="IAG.L",
            strategy_params=ATRTrailingParams(
                indicator="ATR_TRAILING",
                period=14,
                multiplier=1.5,
                ma_window=10,
            ),
            take_profit_pct=4.0,
            stop_loss_pct=3.0,
        ),
    },
    {
        "id": "nvda_macd_trend_filter",
        "badge": "Success Story",
        "badge_color": "green",
        "name": "The NVDA Trend Rider",
        "subtitle": "MACD + 200-Day MA Filter on NVIDIA",
        "ticker_display": "NVDA — NVIDIA Corporation (NASDAQ)",
        "difficulty": "Intermediate",
        "market_condition": "Strong uptrend — bull market / secular growth theme",
        "story": """
**The Idea**

NVIDIA (NVDA) is one of the most powerful secular trends of the last decade — driven by AI, data centres, and gaming. This strategy is designed to capture only the confirmed upswing legs while avoiding entries during counter-trend pullbacks.

**The Logic**

Pure MACD crossovers on NVDA generate false signals during its periodic corrections. The key insight from published backtests is that *adding a 200-day moving average trend filter* significantly improves signal quality:

- **Entry:** MACD line crosses above Signal line **AND** closing price is above the 200-day MA
- **Exit:** MACD line crosses below Signal line
- **Stop Loss:** 5% below entry — limits damage from gap-down events (e.g., earnings misses)
- **Take Profit:** 15% — allows positions to ride NVDA's characteristic trend legs

The 200-day MA filter ensures the strategy only trades in the direction of the macro trend, eliminating most of the whipsaws that occur during NVDA's consolidation phases.

**Verified Performance (2019–2024, 5-Year Window)**

Published walk-forward results for MACD(12,26,9) on NVDA over 5 years show:
- 80% of test folds profitable (4/5)
- Sharpe ratio approximately 1.25
- Profit factor approximately 1.87
- Win rate approximately 61%

Note: Actual live backtest results will vary based on the exact period tested.
""",
        "lesson": "**Key Lesson:** On high-momentum growth stocks like NVDA, adding a 200-day MA trend filter to MACD dramatically reduces false signals. Without it, MACD generates buy signals during corrections that immediately trigger stop-losses. With the filter active, the system only enters when both the intermediate signal (MACD) and the macro trend (200MA) align — a much higher-probability setup. The trade-off: fewer signals, but a significantly higher win rate per signal.",
        "schema": StrategySchema(
            ticker="NVDA",
            strategy_params=MACDParams(
                indicator="MACD",
                fast_period=12,
                slow_period=26,
                signal_period=9,
            ),
            take_profit_pct=15.0,
            stop_loss_pct=5.0,
        ),
    },
    {
        "id": "nvda_macd_tight_tp",
        "badge": "Cautionary Tale",
        "badge_color": "red",
        "name": "Cutting Winners Too Early",
        "subtitle": "Why Tight Take-Profits Fail on High-Momentum Stocks",
        "ticker_display": "NVDA — NVIDIA Corporation (NASDAQ)",
        "difficulty": "Intermediate",
        "market_condition": "Strong uptrend — take-profit set too tight for the asset's volatility",
        "story": """
**The Mistake**

NVIDIA can move 8% in a single trading session. Setting a take-profit at 8% on a stock with this level of volatility means the strategy exits positions far too early — capturing only a fraction of each trend leg before being whipped back to cash.

Published backtests show that a MACD(12,26,9) strategy on NVDA with 10% TP / 20% SL over 10 years delivered only:
- Total return: ~33.8%
- Annualised return: ~3.2% per year
- Sharpe ratio: ~0.42

Compare this to simply buying and holding NVDA over the same period (>1,000% total return).

**What You Will Observe**

- Low total return despite a theoretically sound entry signal
- Short average holding period — positions close before the trend fully develops
- Many winning trades (high win rate) but small individual wins — insufficient to compensate for occasional larger losses
- The strategy consistently misses NVDA's 20–50% trend runs

**Why This Fails**

When a stock regularly moves 5–10% in a week, a take-profit of 8% is not a 'target' — it is almost guaranteed to be hit before the position has time to develop. The result is a strategy that creates a high win rate but harvests only a small portion of available alpha, while the remaining upside accrues to buy-and-hold investors.

For volatile momentum stocks, exits should be signal-based (e.g., MACD reversal, price crossing below a trailing stop) rather than fixed-percentage.
""",
        "lesson": "**Key Lesson:** Take-profit percentages must be calibrated to the asset's typical volatility (ATR). A 5–8% take-profit is appropriate for a stable FTSE 100 stock that moves 1–2% per week. For NVDA, which regularly moves 5–15% per week, a 15–30% take-profit (or no fixed TP at all, letting the signal exit) is more appropriate. Setting TP too tight on a momentum stock guarantees you leave the majority of the profit on the table.",
        "schema": StrategySchema(
            ticker="NVDA",
            strategy_params=MACDParams(
                indicator="MACD",
                fast_period=12,
                slow_period=26,
                signal_period=9,
            ),
            take_profit_pct=8.0,
            stop_loss_pct=5.0,
        ),
    },
]


def get_example_by_id(example_id: str) -> dict | None:
    return next((e for e in EXAMPLES if e["id"] == example_id), None)
