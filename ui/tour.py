"""
ui/tour.py
Redesigned interactive guided tour for Quant Lab.
Updated to cover Strategy Lab, Health Check, Scorecard, AI Improvement Loop, and Strategy I/O.
Professional tone — no emojis. Progress map with step highlights.
"""

import streamlit as st

DEMO_PROMPT = "Buy BP.L when RSI drops below 30 and sell when it rises above 70, with a 5% stop loss and 8% take profit."

# ── Tour step definitions ─────────────────────────────────────────────────────
TOUR_STEPS = [
    {
        "title": "Welcome to Quant Lab",
        "tab": None,
        "tag": "Intro",
        "body": """
Quant Lab is a professional-grade algorithmic trading research platform.

**What it does:** You describe a trading idea — in plain English or by configuring parameters directly — and the platform back-tests it against real historical market data. The results tell you objectively whether the idea has edge.

**Who it is designed for:** Traders who want to move beyond intuition, and developers or quant researchers who want a rapid, integrated research environment.

**Platform Sections**

| Section | Purpose |
|---|---|
| Strategy Lab | Build strategies without technical knowledge |
| Backtest | Simulate a strategy on historical data |
| Screener | Find the best assets for a given strategy |
| Optimiser | Grid-search parameter space for optimal config |
| Walk-Forward | Validate strategies against overfitting |
| Research Library | Pre-built reference strategies with lessons |

**New this version:** Strategy Lab, Health Check, Performance Score, AI Improvement Loop, and Strategy Save/Export.
""",
        "action": "Press **Next** to begin the tour. Use the step map above to jump to any section.",
    },
    {
        "title": "Step 1 — Strategy Lab: Build Your Strategy",
        "tab": "Strategy Lab",
        "tag": "Lab",
        "body": """
The **Strategy Lab** is the recommended starting point, especially if you are new to algorithmic trading.

**Two Modes**

**Answer Questions (Hypothesis Builder)**
Answer three plain-English questions:
1. What do you believe about the stock's near-term behaviour?
2. How long would you hold a position?
3. How much loss per trade can you tolerate?

The platform maps your answers to a correctly configured strategy — no knowledge of RSI or MACD required.

**Pick a Template (Blueprint Library)**
Five pre-built strategy blueprints, each with:
- An explanation of *why* the strategy works
- The conditions under which it *fails*
- The market type it is designed for

Blueprints can be loaded with a single click and immediately back-tested.

**Output**
Either path produces a validated strategy schema — the precise specification used by the back-test engine.
""",
        "action": "Navigate to the **Strategy Lab** tab. Choose either mode and build or load a strategy. Then press **Next**.",
    },
    {
        "title": "Step 2 — Strategy Health Check",
        "tab": "Strategy Lab",
        "tag": "Health",
        "body": """
Once a strategy is active, the **Strategy Health Check** at the bottom of the Strategy Lab tab performs an automated pre-flight review before you commit to running a back-test.

**Technical Parameter Checks**
- Are the RSI thresholds set too close together? (Low signal count risk)
- Is the fast MA window larger than the slow MA? (Invalid crossover)
- Is the stop loss tighter than typical daily volatility for this asset? (Constant stop-out risk)
- Is the reward-to-risk ratio (Take Profit / Stop Loss) below 1.5? (Poor expectancy)

**Fundamental Health Checks**
These checks assess the *quality* of the underlying business:

| Check | Why It Matters |
|---|---|
| P/E Ratio | Negative PE = company losing money. Technical signals on declining businesses often fail. |
| Debt/Equity | High leverage = vulnerable to rate rises and macro shocks |
| Liquidity (Current Ratio) | Below 1.0 = more short-term debts than assets |
| Profit Margin | Negative margin = no earnings floor under the stock price |
| Revenue Growth | Shrinking revenue = deteriorating business fundamentals |
| Return on Equity | Low ROE = management not generating returns on capital |

**Overall Verdict**
Red = critical issues found. Fix before back-testing.
Yellow = warnings. Back-test will run but inspect results carefully.
Green = all checks passed.
""",
        "action": "With a strategy loaded, scroll to **Strategy Health Check** and click **Run Full Health Check**. Review the results. Then press **Next**.",
    },
    {
        "title": "Step 3 — Sidebar Strategy Builder",
        "tab": None,
        "tag": "Builder",
        "body": """
The **sidebar** provides direct, technical control over strategy parameters — useful for fine-tuning after the Lab has given you a starting point.

**Natural Language (AI)**
Describe the strategy in plain English. The Groq / Llama-3.3 model parses your intent and produces a validated strategy schema. Supported indicators: RSI, SMA Crossover, Bollinger Bands, MACD, ATR Trailing Stop.

**Manual Setup**
Configure each parameter via sliders and dropdowns. The parameter set changes dynamically based on the selected indicator.

**Active Strategy Panel**
Always shows the current active strategy. Expand **View Parameters** to inspect the raw JSON schema — useful for debugging or sharing a configuration with a colleague.

**Strategy Save and Export**
Below the active strategy panel, you will find three options:
- **Save Strategy** — persists the current strategy to the browser session
- **Export as JSON** — downloads the strategy schema as a `.json` file for sharing or documentation
- **Import Strategy** — upload a previously exported JSON file to restore any strategy instantly
""",
        "action": "Inspect the sidebar. Try the **Save Strategy** and **Export as JSON** buttons. Then press **Next**.",
    },
    {
        "title": "Step 4 — Running a Backtest",
        "tab": "Backtest",
        "tag": "Backtest",
        "body": """
Navigate to the **Backtest** tab.

**Before Running**
The **Strategy Reference** panel (expandable) explains:
- How the active indicator generates buy and sell signals
- The market conditions it is designed for
- Its known failure modes — critical for interpreting results

Select a **Historical Period** (3 months to 5 years). Longer periods provide more trades and statistical confidence, but may span different market regimes.

**What Happens During a Backtest**
1. Price data is fetched from Yahoo Finance for the selected period
2. The engine applies strategy rules sequentially to every trading day
3. Buy and sell signals are recorded with timestamps and prices
4. Stop-loss and take-profit exits are enforced
5. Performance metrics are calculated from the complete trade record

**Execution time:** 3–8 seconds depending on the date range.
""",
        "action": "Click **Run Backtest**. Wait for results to appear. Then press **Next**.",
    },
    {
        "title": "Step 5 — Interpreting the Metrics",
        "tab": "Backtest",
        "tag": "Metrics",
        "body": """
After the backtest completes, twelve performance metrics are displayed.

**Row 1 — Core Performance**

| Metric | What to Look For |
|---|---|
| Total Return (%) | Positive. Compare to buy-and-hold as a baseline. |
| Win Rate (%) | Above 45% is acceptable if Avg Win > Avg Loss |
| Max Drawdown (%) | The lower (less negative) the better. Below -20% is a concern. |
| Total Trades | Too few (<5) = insufficient data. Too many (>100/yr) = likely noisy. |

**Row 2 — Risk-Adjusted Performance**

| Metric | Benchmark |
|---|---|
| Sharpe Ratio | >1.0 good, >2.0 excellent |
| Sortino Ratio | Should exceed Sharpe (penalises only downside) |
| Calmar Ratio | >1.0 means annual return exceeds max drawdown |
| Profit Factor | >1.5 indicates a consistent positive edge |

**Row 3 — Trade Quality**
Avg Win vs Avg Loss — the ratio determines expected value per trade, regardless of win rate.
""",
        "action": "Examine all three metric rows. Hover the info icon on each card for an extended explanation. Then press **Next**.",
    },
    {
        "title": "Step 6 — Performance Score Card",
        "tab": "Backtest",
        "tag": "Score",
        "body": """
Below the metrics rows, the **Performance Score Card** condenses all twelve metrics into a single **A–F grade** with four weighted component scores.

**Grading Components**

| Component | Weight | What It Measures |
|---|---|---|
| Return | 35% | Total return vs benchmark |
| Risk | 30% | Max drawdown and Sharpe ratio |
| Consistency | 20% | Win rate and profit factor |
| Risk-Adjusted | 15% | Sortino and Calmar ratios |

**Grade Scale**
- **A (80–100)** — Exceptional. Rare. Verify with Walk-Forward before trusting.
- **B (65–79)** — Strong. A good starting point for further refinement.
- **C (50–64)** — Mediocre. Investigate weak components before optimising.
- **D (35–49)** — Poor. Likely a wrong strategy-asset match or flawed parameters.
- **F (<35)** — Failing. Rethink the hypothesis entirely.

The **verdict** below the bars gives a plain-English summary of where the strategy stands and what to focus on improving.
""",
        "action": "Read the Score Card grade and verdict. Identify which component score is weakest. Then press **Next**.",
    },
    {
        "title": "Step 7 — AI Improvement Loop",
        "tab": "Backtest",
        "tag": "AI",
        "body": """
The **AI Analysis and Improvement Loop** section closes the research cycle.

**Analyse Results**
Sends the backtest metrics to the AI for a structured written debrief:
- Plain-English interpretation of what the metrics mean for *this specific strategy and asset*
- Why the strategy behaved as it did given the parameters
- Comparison of Sharpe, Sortino, and Profit Factor in context

**Suggest Improvements**
Returns two concrete, one-click-applicable parameter fixes:

Each suggestion contains:
- The parameter to change (e.g., `buy_threshold`)
- The current value → suggested new value
- One sentence explaining *why* this change should improve performance

**One-Click Apply**
Clicking **Apply Fix** automatically updates the active strategy schema with the new parameter value and clears the previous backtest results, prompting you to re-run.

This creates a disciplined iteration loop:
```
Run backtest → Read score → Get AI suggestions → Apply fix → Re-run → Compare
```

Repeat until the grade improves to an acceptable level, then validate with Walk-Forward.
""",
        "action": "Click **Analyse Results**, then **Suggest Improvements**. Apply one fix and re-run the backtest. Then press **Next**.",
    },
    {
        "title": "Step 8 — Screener",
        "tab": "Screener",
        "tag": "Screener",
        "body": """
Navigate to the **Screener** tab.

**Problem it solves:** Your strategy works on BP.L. Does it work equally well on SHEL.L, RDSB.L, or XOM? Manually testing each is inefficient.

The Screener runs your active strategy across multiple assets simultaneously and ranks results by total return.

**How to use:**
1. Enter ticker symbols separated by commas (e.g., `BP.L, SHEL.L, AAPL, MSFT`)
2. Select the historical period
3. Click **Run Screener**

**Reading the Output**
- The horizontal bar chart ranks tickers by total return — green = positive, red = negative
- The results table gives the full metric set for each asset
- Use this to identify which assets have the strongest natural fit for the strategy before optimising

**Exchange Suffixes**
UK: `.L` | India NSE: `.NS` | Germany: `.DE` | Canada: `.TO` | Crypto: `-USD`
""",
        "action": "Navigate to the **Screener** tab. Enter two or three tickers and click **Run Screener**. Then press **Next**.",
    },
    {
        "title": "Step 9 — Optimiser",
        "tab": "Optimiser",
        "tag": "Optimise",
        "body": """
Navigate to the **Optimiser** tab.

**Problem it solves:** RSI with period=14 and threshold=30 might not be optimal. Period=11 and threshold=27 could produce substantially better results. Testing every combination manually is impractical.

**Grid Search**
Define a range of values for two parameters. The Optimiser runs one backtest for every combination:
- Period: 8, 10, 12, 14 (4 values) × Buy Threshold: 25, 28, 30, 33 (4 values) = **16 backtests**

**Heatmap**
Results are displayed as a colour matrix. Each cell = one parameter combination.
- Deep teal = highest return
- Deep red = worst loss
- The optimal configuration is visually self-evident

**Critical Warning — Overfitting**
Parameters that perform best on historical data may underperform on new data. This is *curve fitting* — the strategy has memorised the past rather than learned a replicable rule. Always validate optimised parameters with Walk-Forward before treating them as reliable.
""",
        "action": "Navigate to the **Optimiser** tab. Use the default ranges and click **Run Optimisation**. Then press **Next**.",
    },
    {
        "title": "Step 10 — Walk-Forward Validation",
        "tab": "Walk-Forward",
        "tag": "WF",
        "body": """
Navigate to the **Walk-Forward** tab. This is the most rigorous validation step in the platform.

**The Overfitting Test**
A strategy optimised on the full historical dataset may have simply memorised its specific patterns. Walk-Forward tests whether the strategy generalises to *unseen* data.

**Method — Rolling Window**
The data is divided into sequential folds. Each fold contains a training period and a test period:

```
Fold 1: [==== In-Sample (70%) ====][= Out-of-Sample (30%) =]
Fold 2:       [==== In-Sample (70%) ====][= Out-of-Sample (30%) =]
Fold 3:             [==== In-Sample (70%) ====][= Out-of-Sample (30%) =]
```

The strategy is applied to each **out-of-sample** period — data it was never calibrated on. Consistent positive results across folds indicate genuine predictive power.

**Interpreting the Verdict**
- 80%+ of test folds profitable → Out-of-sample validity demonstrated
- 50–80% → Mixed — investigate further
- Below 50% → Evidence of overfitting — do not deploy

The fold equity curves are displayed as overlaid lines — consistent upward slope across all folds is the target.
""",
        "action": "Navigate to the **Walk-Forward** tab. Click **Run Walk-Forward Analysis**. Read the fold results and verdict. Then press **Next**.",
    },
    {
        "title": "Step 11 — Saving, Exporting and Importing Strategies",
        "tab": None,
        "tag": "Save/Export",
        "body": """
Quant Lab supports saving and sharing strategies through JSON import/export.

**Save Strategy (Session)**
Saves the current active strategy to the browser session. Useful as a quick checkpoint during a research session before running the Optimiser.

**Export as JSON**
Downloads the full strategy schema as a `.json` file:
```json
{
  "ticker": "BP.L",
  "strategy_params": {
    "indicator": "RSI",
    "period": 14,
    "buy_threshold": 30.0,
    "sell_threshold": 70.0
  },
  "take_profit_pct": 8.0,
  "stop_loss_pct": 5.0
}
```
Use cases:
- Share a strategy with a colleague
- Document a strategy alongside its backtest results
- Re-import after refining parameters externally

**Import from JSON**
Upload a previously exported `.json` file. The schema is validated on import — invalid or malformed files are rejected with a clear error message. On success, the imported strategy becomes the active strategy immediately.

Find these controls in the **sidebar under the Active Strategy panel**.
""",
        "action": "In the sidebar, try **Export as JSON** to download the current strategy. Then press **Next**.",
    },
    {
        "title": "Step 12 — Research Library",
        "tab": "Research Library",
        "tag": "Library",
        "body": """
Navigate to the **Research Library** tab.

Six pre-configured reference strategies are provided:

**Success Stories**
Three strategies matched to the right asset, indicator, and market conditions. These demonstrate what well-configured strategies look like in practice.

**Cautionary Tales**
Three strategies illustrating common beginner mistakes:
- Using a trend-following strategy on a sideways market
- RSI thresholds set too close together (excessive signal noise)
- Stop loss tighter than the asset's normal daily volatility

**Each Example Includes**
- Structured design rationale
- Asset and market-condition context
- Full parameter detail
- A **Load and Run Backtest** button — fetches live data and displays results immediately
- A **Key Lesson** explaining the conceptual takeaway

**Learning Path**
1. Run all three Success Stories — note the grade and metrics
2. Run all three Cautionary Tales — compare against the successes
3. Identify the pattern differences in Profit Factor, Win Rate, and Max Drawdown
""",
        "action": "Navigate to the **Research Library** tab. Run one Success Story and one Cautionary Tale. Compare their Score Card grades. Then press **Next**.",
    },
    {
        "title": "Tour Complete — Recommended Workflow",
        "tab": None,
        "tag": "Done",
        "body": """
You have completed the full Quant Lab guided tour.

**Recommended Workflow for a New Strategy**

```
1. Strategy Lab (Hypothesis Builder or Blueprint)
        ↓
2. Health Check (Technical + Fundamental)
        ↓
3. Backtest → Read Score Card
        ↓
4. AI Suggest Improvements → Apply → Re-backtest
        ↓
5. Screener (find best asset for this strategy)
        ↓
6. Optimiser (grid search best parameter config)
        ↓
7. Walk-Forward (validate out-of-sample)
        ↓
8. Export strategy JSON (document + share)
```

**Important Disclaimer**
Past performance does not guarantee future results. Quant Lab is a research and educational platform. All results are hypothetical backtests. Real trading involves transaction costs, slippage, liquidity constraints, and market impact not modelled here.
""",
        "action": "Click **End Tour** to close this guide and explore the platform freely.",
    },
]


# ── Session helpers ───────────────────────────────────────────────────────────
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


# ── Step map renderer ─────────────────────────────────────────────────────────
def _render_step_map(current_idx: int):
    """Renders a horizontal clickable step map above the tour card."""
    tags = [s["tag"] for s in TOUR_STEPS]
    cols = st.columns(len(tags))
    for i, (col, tag) in enumerate(zip(cols, tags)):
        with col:
            is_done    = i < current_idx
            is_current = i == current_idx
            color   = "#10b981" if is_done else ("#3b82f6" if is_current else "rgba(255,255,255,0.1)")
            text_c  = "#ffffff" if (is_done or is_current) else "#8899b4"
            border  = f"2px solid {'#3b82f6' if is_current else 'transparent'}"
            label   = "✓" if is_done else str(i + 1)
            st.markdown(
                f"<div style='text-align:center;cursor:pointer'>"
                f"<div style='width:24px;height:24px;border-radius:50%;background:{color};"
                f"border:{border};display:flex;align-items:center;justify-content:center;"
                f"margin:0 auto 3px;font-size:10px;font-weight:700;color:#fff'>{label}</div>"
                f"<div style='font-size:9px;font-weight:600;letter-spacing:0.06em;"
                f"text-transform:uppercase;color:{text_c};line-height:1.2'>{tag}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )


# ── Main render function ──────────────────────────────────────────────────────
def render_tour_guide():
    """
    Renders the full interactive tour panel.
    Returns None (tab navigation is handled by step body copy).
    """
    if not st.session_state.get("tour_active"):
        return None

    step_idx = st.session_state.get("tour_step", 0)
    step     = TOUR_STEPS[step_idx]
    total    = len(TOUR_STEPS)

    # Progress bar
    progress_pct = (step_idx + 1) / total
    st.progress(
        progress_pct,
        text=f"Guided Tour — Step {step_idx + 1} of {total}  ·  {step['tag']}",
    )

    # Step map
    _render_step_map(step_idx)
    st.markdown("<div style='margin-top:12px'></div>", unsafe_allow_html=True)

    # Tour card
    with st.container(border=True):
        # Header row
        col_title, col_close = st.columns([10, 1])
        with col_title:
            tab_label = f"  ·  Navigate to: **{step['tab']}**" if step.get("tab") else ""
            st.markdown(
                f"<div style='font-size:9px;font-weight:700;letter-spacing:0.12em;"
                f"text-transform:uppercase;color:#3b82f6;margin-bottom:4px'>Step {step_idx + 1} of {total}{tab_label}</div>",
                unsafe_allow_html=True,
            )
            st.markdown(f"### {step['title']}")
        with col_close:
            st.markdown("<div style='margin-top:20px'></div>", unsafe_allow_html=True)
            if st.button("✕", key="tour_close_btn", help="Exit the guided tour"):
                end_tour()
                st.rerun()

        # Body
        st.markdown(step["body"])

        # Action callout
        st.markdown(
            f"<div style='background:rgba(59,130,246,0.08);border:1px solid rgba(59,130,246,0.2);"
            f"border-left:3px solid #3b82f6;border-radius:4px;padding:10px 14px;"
            f"margin-top:8px;font-size:12.5px;color:#eaf0fb'>"
            f"<span style='font-size:10px;font-weight:700;letter-spacing:0.1em;"
            f"text-transform:uppercase;color:#3b82f6'>Action Required</span><br>{step['action']}"
            f"</div>",
            unsafe_allow_html=True,
        )

        st.markdown("<div style='margin-top:12px'></div>", unsafe_allow_html=True)

        # Navigation row
        nav1, nav_jump, nav2 = st.columns([2, 4, 2])
        with nav1:
            if step_idx > 0:
                if st.button("Back", key="tour_back_btn", use_container_width=True):
                    prev_step()
                    st.rerun()

        with nav_jump:
            # Quick-jump selector
            jump_options = [f"{i+1}. {s['tag']}" for i, s in enumerate(TOUR_STEPS)]
            selected_jump = st.selectbox(
                "Jump to step",
                jump_options,
                index=step_idx,
                key="tour_jump_select",
                label_visibility="collapsed",
            )
            jump_idx = jump_options.index(selected_jump)
            if jump_idx != step_idx:
                st.session_state["tour_step"] = jump_idx
                st.rerun()

        with nav2:
            is_last = step_idx == total - 1
            label   = "End Tour" if is_last else "Next"
            btn_type = "primary" if is_last else "secondary"
            if st.button(label, key="tour_next_btn", type=btn_type, use_container_width=True):
                if is_last:
                    end_tour()
                else:
                    next_step()
                st.rerun()

    st.markdown("---")
    return step.get("tab")
