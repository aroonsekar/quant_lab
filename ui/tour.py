"""
ui/tour.py
Interactive Step-by-Step Demo Tour for Quant Lab.
Professional tone — no emojis. Uses bold headers and structured content.
"""

import streamlit as st

DEMO_PROMPT = "Buy BP.L when RSI drops below 30 and sell when it rises above 70, with a 5% stop loss and 8% take profit."

TOUR_STEPS = [
    {
        "title": "Welcome to Quant Lab",
        "tab": None,
        "body": """
This guided tour walks you through every feature of Quant Lab from first principles.
No prior experience in algorithmic trading is required.

**What Quant Lab Does**

Quant Lab is a quantitative trading research platform. You describe a trading idea — in plain 
English or using manual sliders — and the platform tests it against real historical market data.
The results tell you objectively whether the idea has merit.

**What You Will Learn**

1. How to describe a trading strategy and generate a schema from it
2. How to run a backtest and interpret the results
3. How to screen multiple assets for strategy fit
4. How to optimise parameters and find better configurations
5. How to validate a strategy against overfitting using Walk-Forward analysis

**Navigation**

The application has five main sections accessible via the tabs at the top of the page:
Backtest | Screener | Optimizer | Walk-Forward | Strategy Examples
""",
        "action": "Press **Next** to begin the tour.",
    },
    {
        "title": "The Sidebar — Strategy Builder",
        "tab": None,
        "body": """
The **sidebar on the left** is the primary control panel for building a strategy. 
All strategy configuration flows from here.

**Two Input Modes**

- **Natural Language (AI)** — Describe your strategy in plain English. The AI interprets 
  your intent and produces a validated strategy schema. This is the recommended starting point.
- **Manual Setup** — Directly configure each parameter using dropdowns and sliders. 
  Useful for fine-tuning or when you have a specific parameter combination in mind.

**Below the Builder**

- **Active Strategy** — Once configured, your current strategy is always displayed here.
  Click 'View Parameters' to inspect the raw JSON schema.
- **Glossary** — Definitions of all key terms used throughout the application.
""",
        "action": "Locate the sidebar. Ensure **Natural Language (AI)** is selected. Then press **Next**.",
    },
    {
        "title": "Natural Language Strategy Input",
        "tab": None,
        "body": """
In Natural Language mode, you describe the trading rules as you would explain them to a 
human trader. The AI model (Groq / Llama 3.3) translates your description into a 
machine-readable strategy schema.

**What the AI Parses**

From a single sentence like *"Buy BP.L when RSI drops below 30 and sell when it rises above 70"*, 
the AI extracts:
- **Asset identifier** — BP.L
- **Indicator type** — RSI (Relative Strength Index)
- **Entry condition** — RSI < 30 (oversold)
- **Exit condition** — RSI > 70 (overbought)
- **Risk parameters** — stop loss and take profit percentages if specified

The output is validated against a Pydantic schema before use, ensuring no invalid 
parameter combinations are passed to the backtest engine.

**Supported Indicators**

RSI, SMA Crossover, Bollinger Bands, MACD, ATR Trailing Stop.

A demo prompt has been pre-filled in the sidebar for this tour.
""",
        "action": "The demo prompt has been pre-filled. Click **Generate Strategy** in the sidebar. Then press **Next**.",
        "auto_fill": lambda: {"tour_demo_prompt": DEMO_PROMPT},
    },
    {
        "title": "The Generated Strategy Schema",
        "tab": None,
        "body": """
After generation, the sidebar shows *Active: RSI on BP.L*. 

Click **View Parameters** to expand the raw JSON schema. This is the precise 
machine-readable representation of your strategy.

**Schema Field Reference**

```json
{
  "ticker": "BP.L",           // Stock symbol to trade
  "strategy_params": {
    "indicator": "RSI",       // Which indicator generates signals
    "period": 14,             // Look-back window in trading days
    "buy_threshold": 30.0,    // Enter long when RSI falls below this
    "sell_threshold": 70.0    // Exit when RSI rises above this
  },
  "take_profit_pct": 8.0,    // Auto-exit if position gains +8%
  "stop_loss_pct": 5.0       // Auto-exit if position loses -5%
}
```

The AI cannot produce a schema that violates the rules — for example, it cannot set 
fast_period >= slow_period in MACD. Validation is enforced by the schema models.
""",
        "action": "Expand **View Parameters** in the sidebar to inspect the schema. Then press **Next**.",
    },
    {
        "title": "Backtest Tab — Overview",
        "tab": "Backtest",
        "body": """
You are now on the **Backtest** tab. This section simulates your strategy's performance 
against historical market data.

**Before Running**

- **Strategy Reference** — An expandable reference panel explains how the active 
  indicator works, when it should be used, and its known failure modes.
- **Historical Period** — Select how far back to fetch data (3 months to 5 years). 
  Longer periods provide more statistical reliability but may span different market regimes.
- **Run Backtest** — Initiates the simulation.

**What Happens During a Backtest**

1. Price data is fetched from Yahoo Finance for the selected period
2. The backtest engine applies your strategy rules to every trading day sequentially
3. Simulated trades are recorded — entries, exits, stop-losses, take-profits
4. Performance metrics are calculated from the complete trade record
""",
        "action": "Click **Run Backtest** and wait approximately 5–10 seconds for results. Then press **Next**.",
    },
    {
        "title": "Core Performance Metrics",
        "tab": "Backtest",
        "body": """
After the backtest completes, metrics are displayed in three rows. The first row covers 
core performance.

**Total Return (%)**
The aggregate percentage gain or loss across all trades. A 12.5% total return on a 
£1,000 starting balance yields £1,125 at end of period.

**Win Rate (%)**
The percentage of individual trades that were profitable. Important: a 40% win rate 
can still produce positive total returns if the average win substantially exceeds the 
average loss — this is the *reward-to-risk asymmetry* principle.

**Max Drawdown (%)**
The largest peak-to-trough decline in portfolio value during the backtest. A -15% 
max drawdown means the portfolio fell 15% from its high point before recovering. 
This is the primary risk measurement used by institutional fund managers.

**Total Trades**
The number of completed round-trip (entry + exit) trades executed. Extremely high 
trade counts (>100/year on daily charts) often indicate parameter miscalibration.
""",
        "action": "Examine the Core Performance row. Hover over the information icon on each metric for an extended explanation. Then press **Next**.",
    },
    {
        "title": "Risk-Adjusted Performance Metrics",
        "tab": "Backtest",
        "body": """
The second metrics row shows **risk-adjusted** metrics. These are used by professional 
fund managers to compare strategies fairly — a 30% return with 50% drawdown is 
far inferior to a 15% return with 5% drawdown.

**Sharpe Ratio** — Annualised return ÷ annualised volatility.
- < 0.0: Net losing strategy
- 0.0 – 1.0: Acceptable
- 1.0 – 2.0: Good
- > 2.0: Excellent (difficult to achieve consistently)

**Sortino Ratio** — Like Sharpe, but only penalises *downside* volatility. 
Large upward moves should not count against the strategy.

**Calmar Ratio** — Annualised return ÷ max drawdown. A Calmar > 1.0 means 
the strategy's annual return exceeds its worst historical loss.

**Profit Factor** — Total gross profit ÷ total gross loss.
- < 1.0: Net loser
- 1.0 – 1.5: Breakeven to acceptable
- > 1.5: Good
- > 2.0: Strong edge
""",
        "action": "Review the Risk-Adjusted Performance row. Then press **Next**.",
    },
    {
        "title": "Trade Quality Metrics",
        "tab": "Backtest",
        "body": """
The third metrics row focuses on *individual trade quality*.

**Avg Win (£)**
The mean profit per profitable trade. This is what you make when the strategy is right.

**Avg Loss (£)**
The mean loss per losing trade. This is what you give back when the strategy is wrong.

**The Critical Relationship**

If Avg Win > Avg Loss, the strategy has a positive expected value per trade — 
even with a win rate below 50%. This is the basis of professional trading systems.

Example calculation:
- Win Rate: 40% | Avg Win: £50 | Avg Loss: £20
- Expected value per trade = (0.40 × £50) − (0.60 × £20) = £8.00 > 0

**Max Drawdown Duration (days)**
The longest consecutive period during which the portfolio remained below its previous 
peak. A long duration indicates slow recovery from losses — relevant for assessing 
the psychological and capital-deployment cost of holding the strategy.
""",
        "action": "Review the Trade Quality row. Then press **Next** to examine the chart.",
    },
    {
        "title": "Trade Visualisation Chart",
        "tab": "Backtest",
        "body": """
Scroll to the **Trade Visualisation** section below the metrics.

**Upper Chart — Price and Trade Signals**

The candlestick chart shows the daily Open, High, Low, Close (OHLC) price for the 
selected asset. Overlaid on the price:
- Green upward triangles = Buy signal (strategy entered a long position)
- Red downward triangles = Sell signal (strategy exited the position)

**Lower Chart — Equity Curve**

A continuous line showing total portfolio value from the starting capital through 
each trade. 

- Consistently rising curve = positive expected value
- Prolonged flat periods = strategy out of market (no signals)
- Sharp dips = losing trades or drawdown periods

**Chart Interaction**

- Click and drag to zoom into a specific date range
- Hover over any point for the exact date, price, and portfolio value
- Double-click to reset the view
""",
        "action": "Scroll down to inspect the chart. Hover over a trade marker to examine the entry price and date. Then press **Next**.",
    },
    {
        "title": "AI Results Analysis",
        "tab": "Backtest",
        "body": """
The **Analyze Results with AI** button sends your strategy schema and all twelve 
computed metrics to the LLM for a structured written debrief.

**The AI Produces Two Outputs**

**1. Performance Interpretation**
A factual explanation of what the metrics reveal about this particular strategy 
on this particular asset and time period. For example:
> *"The RSI strategy produced 8 trades with a 62% win rate. The subdued total return 
> reflects BP.L's range-bound behaviour in Q3 2024, during which RSI signals fired 
> correctly but price moves were small relative to the take-profit threshold."*

**2. Parameter Improvement Suggestions**
Specific, numerical parameter adjustments with a rationale:
> *"Reducing the RSI period from 14 to 10 increases responsiveness to short-term 
> momentum shifts. This should raise trade frequency and improve capture of the 
> smaller oscillations observed in this dataset."*

This closes the research loop: AI designs the strategy → you test it → 
AI interprets results and suggests refinements.
""",
        "action": "Click **Analyze Results with AI** and read the output. Then press **Next** to explore the Screener.",
    },
    {
        "title": "Screener — Multi-Asset Comparison",
        "tab": "Screener",
        "body": """
Navigate to the **Screener** tab.

**The Problem It Solves**

Your strategy has demonstrated some positive behaviour on BP.L. But is BP.L the best 
asset for this strategy, or does Shell (SHEL.L) respond better to the same RSI rules? 
Manually testing each ticker is inefficient.

The Screener runs your active strategy across multiple assets simultaneously and ranks 
the results by total return.

**How to Use**

1. Enter ticker symbols in the input field, separated by commas
2. UK-listed stocks use the `.L` suffix (e.g., BP.L, SHEL.L); US stocks use plain symbols (AAPL)
3. Select the historical period
4. Click **Run Screener**

**Reading the Output**

- A horizontal bar chart ranks tickers by total return (green = positive, red = negative)
- The results table provides the full metric set for each ticker
- A ticker with consistently positive results across multiple strategies is a stronger candidate
""",
        "action": "Navigate to the **Screener** tab. Keep the pre-filled tickers and click **Run Screener**. Then press **Next**.",
    },
    {
        "title": "Optimizer — Grid Search",
        "tab": "Optimizer",
        "body": """
Navigate to the **Optimizer** tab.

**The Problem It Solves**

You are using RSI with period = 14 and buy threshold = 30. But period = 11 and threshold = 28 
might produce materially better results. Manually testing each combination is impractical 
beyond a few parameters.

**What Grid Search Does**

The Optimizer tests every combination of parameter values you specify. If you define:
- Period: 8, 10, 12, 14 (4 values)
- Buy Threshold: 25, 30, 35 (3 values)

It runs 4 × 3 = 12 separate backtests and ranks them.

**Reading the Heatmap**

The heatmap displays results as a colour matrix. Each cell represents one parameter 
combination. Dark green = highest return; dark red = worst loss. The optimal cell 
is self-evident visually.

**Critical Warning — Overfitting**

The parameters that perform best on historical data may underperform on future data. 
This is *overfitting* — memorising the past rather than learning a replicable pattern. 
The Walk-Forward tab exists specifically to test for this.
""",
        "action": "Navigate to the **Optimizer** tab. Use the default ranges and click **Run Optimization**. Then press **Next**.",
    },
    {
        "title": "Walk-Forward Analysis — Anti-Overfitting",
        "tab": "Walk-Forward",
        "body": """
Navigate to the **Walk-Forward** tab. This is the most rigorous feature in the platform.

**The Overfitting Problem**

A strategy optimised on 2024 data may have simply memorised that year's specific patterns. 
Applied to 2025 data, it may fail entirely. Walk-Forward analysis detects this.

**The Method**

The full data period is divided into sequential folds. Each fold contains a training period 
and a test period:

```
Fold 1: [==== Training (70%) ====][= Test (30%) =]
Fold 2:       [==== Training (70%) ====][= Test (30%) =]
Fold 3:             [==== Training (70%) ====][= Test (30%) =]
```

The strategy is applied to each **test** period — data it was never calibrated on. 
Consistent positive test results indicate genuine predictive power. 
Collapse on test data indicates overfitting.

**Reading the Verdict**

- 80%+ of test folds profitable = Strategy has demonstrable out-of-sample validity
- 50–80% = Mixed — requires further investigation
- Below 50% = Evidence of overfitting — do not deploy
""",
        "action": "Navigate to the **Walk-Forward** tab. Click **Run Walk-Forward Analysis**. Read the fold table and verdict. Then press **Next**.",
    },
    {
        "title": "Manual Setup Mode",
        "tab": None,
        "body": """
Return to the sidebar and click **Manual Setup** to see direct parameter control.

**Available Settings**

**Ticker** — The asset symbol. UK-listed stocks require the `.L` suffix (BP.L, SHEL.L). 
US stocks use plain symbols (AAPL, TSLA, MSFT).

**Indicator** — Five options, each suited to a different market regime:

| Indicator | Market Type |
|---|---|
| RSI | Range-bound / Oscillating |
| SMA Crossover | Trending |
| Bollinger Bands | Mean-reverting |
| MACD | Momentum / Trend confirmation |
| ATR Trailing | High-volatility trending |

**Take Profit (%)** — The strategy auto-exits a winning position when it reaches 
this return level, protecting gains before a potential reversal.

**Stop Loss (%)** — The strategy auto-exits a losing position when it falls to 
this loss level, capping downside risk on each trade.
""",
        "action": "Click **Manual Setup** in the sidebar. Try changing the indicator to see how the parameter sliders change. Then press **Next**.",
    },
    {
        "title": "Strategy Examples Library",
        "tab": "Strategy Examples",
        "body": """
Navigate to the **Strategy Examples** tab.

This section provides six pre-configured strategies for immediate study:
- Three **Success Stories** — strategies matched to the right asset and market conditions
- Three **Cautionary Tales** — strategies demonstrating common beginner mistakes

Each example includes:
- A structured analysis of the strategy's design rationale
- Asset and market-condition metadata
- Expandable parameter details
- A **Load and Run Live Backtest** button that fetches real market data and displays results
- A **Key Lesson** explaining what the results reveal conceptually

**Recommended Learning Sequence**

1. Run all three Success Stories and read their lessons
2. Run all three Cautionary Tales — compare their metrics against the successes
3. Note the difference in Total Trades, Win Rate, and Profit Factor between good and poor strategies
4. Return to the Backtest tab and build your own strategy based on what you observed
""",
        "action": "Navigate to the **Strategy Examples** tab. Run at least one Success Story and one Cautionary Tale. Then press **Next** for the final summary.",
    },
    {
        "title": "Tour Complete — Summary and Next Steps",
        "tab": None,
        "body": """
You have completed the full Quant Lab guided tour.

**Summary of Sections Covered**

| Section | Purpose |
|---|---|
| Strategy Builder | Create strategies via AI or manual parameter input |
| Backtest | Simulate strategy performance on historical data, 12 metrics |
| Screener | Identify which assets respond best to a given strategy |
| Optimizer | Grid-search parameter space to find optimal configurations |
| Walk-Forward | Validate out-of-sample performance — detects overfitting |
| Strategy Examples | Curated reference strategies with load-and-run capability |

**Recommended Workflow for a New Strategy**

1. Describe your idea in the AI builder or configure it manually
2. Run a backtest on the primary asset — assess the 12 metrics
3. Use the Screener to find additional assets with strong fit
4. Push the best asset/strategy combination through the Optimizer
5. Validate optimised parameters with Walk-Forward analysis
6. If Walk-Forward produces consistent positive test folds — the strategy has merit

**Important Disclaimer**

Past performance does not guarantee future results. Quant Lab is a research 
and educational platform. All results are hypothetical backtests. Real trading 
involves additional factors including transaction costs, slippage, liquidity 
constraints, and market impact that are not modelled here.
""",
        "action": "Click **End Tour** to close this guide and explore the platform freely.",
    },
]


def start_tour():
    st.session_state["tour_active"] = True
    st.session_state["tour_step"] = 0
    st.session_state["tour_demo_prompt"] = DEMO_PROMPT


def end_tour():
    st.session_state["tour_active"] = False
    st.session_state.pop("tour_step", None)
    st.session_state.pop("tour_demo_prompt", None)


def next_step():
    current = st.session_state.get("tour_step", 0)
    if current < len(TOUR_STEPS) - 1:
        st.session_state["tour_step"] = current + 1
    else:
        end_tour()


def prev_step():
    current = st.session_state.get("tour_step", 0)
    if current > 0:
        st.session_state["tour_step"] = current - 1


def render_tour_guide():
    """
    Renders the tour guide panel. Returns None (tab hint removed — use step title instead).
    """
    if not st.session_state.get("tour_active"):
        return None

    step_idx = st.session_state.get("tour_step", 0)
    step = TOUR_STEPS[step_idx]
    total = len(TOUR_STEPS)

    progress_pct = (step_idx + 1) / total
    st.progress(progress_pct, text=f"Guided Tour — Step {step_idx + 1} of {total}")

    with st.container(border=True):
        col_title, col_close = st.columns([10, 1])
        with col_title:
            st.markdown(f"### {step['title']}")
        with col_close:
            if st.button("X", key="tour_close_btn", help="Exit the guided tour"):
                end_tour()
                st.rerun()

        st.markdown(step["body"])
        st.info(f"**Action required:** {step['action']}")

        nav1, _, nav2 = st.columns([2, 5, 2])
        with nav1:
            if step_idx > 0:
                if st.button("Back", key="tour_back_btn"):
                    prev_step()
                    st.rerun()
        with nav2:
            is_last = step_idx == total - 1
            label = "End Tour" if is_last else "Next"
            if st.button(label, key="tour_next_btn", type="primary" if is_last else "secondary"):
                if is_last:
                    end_tour()
                else:
                    next_step()
                st.rerun()

    st.markdown("---")
    return step.get("tab")
