"""
app.py - Quant Lab: Algorithmic Trading Research Lab
Main Streamlit application with tabs:
  🧪 Strategy Lab | Backtest | 🔍 Screener | ⚙️ Optimizer | 📈 Walk-Forward | 📚 Examples
"""

import streamlit as st
import pandas as pd

from models.strategy import (
    StrategySchema, RSIParams, SMACrossoverParams, BollingerBandsParams,
    MACDParams, ATRTrailingParams,
)
from core.data import fetch_stock_data, fetch_multiple_tickers
from core.engine import run_backtest, run_screener, optimize_strategy, walk_forward_backtest
from core.metrics import compute_metrics
from core.health import run_health_checks
from core.scorecard import compute_scorecard
from core.fundamentals import analyse_fundamentals
from ui.charts import (
    create_backtest_chart, create_screener_chart,
    create_optimization_heatmap, create_walk_forward_chart,
)
from ui.components import metric_card, indicator_guide, glossary_expander, period_selector
from ui.tour import render_tour_guide, start_tour, DEMO_PROMPT
from ui.examples import EXAMPLES
from ui.wizard import render_hypothesis_builder, render_blueprint_library
from llm.client import generate_strategy, analyze_backtest
from llm.improvement import suggest_improvements
from ui.styles import inject_css
from ui.components import section_header, scorecard_display, live_indicator, hero_card
from core.export import (
    build_metrics_csv, build_trade_log_csv, build_equity_csv,
    build_json_report, build_chart_html,
)

# ============================================================
# Page Config & Global Styles
# ============================================================
st.set_page_config(
    layout="wide",
    page_title="Quant Lab — Algorithmic Research Platform",
    page_icon="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>Q</text></svg>",
    initial_sidebar_state="expanded",
)

inject_css(dark_mode=True)

# Professional header — no emojis
st.markdown(
    "<div style='margin-bottom:0.2rem'></div>",
    unsafe_allow_html=True,
)
col_title, col_live = st.columns([5, 1])
with col_title:
    st.title("Quant Lab")
    st.caption("Algorithmic trading research platform — backtest, screen, optimise, and validate strategies with AI.")
with col_live:
    st.markdown("<div style='margin-top:16px'></div>", unsafe_allow_html=True)
    live_indicator("Market Data Live")

# ============================================================
# Tour Guide — renders at top when tour is active
# ============================================================
render_tour_guide()

# ============================================================
# Sidebar — Strategy Builder (shared across all tabs)
# ============================================================
with st.sidebar:
    # --- Demo Tour Launch ---
    is_tour_active = st.session_state.get("tour_active", False)
    if not is_tour_active:
        if st.button(
            " Start Interactive Demo Tour",
            use_container_width=True,
            type="primary",
            help="A step-by-step guided walkthrough of every feature in Quant Lab. Perfect for first-time users.",
        ):
            start_tour()
            st.rerun()
    else:
        step_num = st.session_state.get("tour_step", 0) + 1
        st.info(f" Tour in progress — Step {step_num}/16")

    st.header("Strategy Builder")
    st.markdown("---")


    input_mode = st.radio(
        "Input Method",
        [" Natural Language (AI)", " Manual Setup"],
        help="Use AI to describe your strategy in plain English, or configure it manually using dropdowns and sliders."
    )

    # --- Natural Language Mode ---
    if input_mode == " Natural Language (AI)":
        # If tour is active and has a demo prompt, pre-fill it
        tour_prompt = st.session_state.get("tour_demo_prompt", "")
        prompt = st.text_area(
            "Describe your strategy:",
            value=tour_prompt,
            height=130,
            placeholder="e.g., Buy BP.L when RSI drops below 30 and sell when it rises above 70.",
            help="Write what you'd tell a human trader. The AI will translate it into a parameters schema."
        )
        if st.button("Generate Strategy", use_container_width=True):
            if not prompt.strip():
                st.warning("Please enter a strategy description.")
            else:
                with st.spinner("AI is designing the strategy..."):
                    try:
                        schema = generate_strategy(prompt)
                        st.session_state["schema"] = schema
                        st.success(f"Strategy generated: **{schema.strategy_params.indicator}** on **{schema.ticker}**")
                    except Exception as e:
                        st.error(f"Error: {e}")

    # --- Manual Setup Mode ---
    else:
        ticker_input = st.text_input(
            "Ticker Symbol",
            value="BP.L",
            help="The stock exchange symbol. For London Stock Exchange add '.L' (e.g., BP.L). For US stocks use plain symbols (e.g., AAPL)."
        )

        indicator_choice = st.selectbox(
            "Indicator",
            ["RSI", "SMA_CROSSOVER", "BOLLINGER_BANDS", "MACD", "ATR_TRAILING"],
            help="The technical indicator that generates buy/sell signals. Use the guide below for help choosing."
        )

        # Indicator-specific parameter sliders
        if indicator_choice == "RSI":
            period = st.slider("RSI Period", 2, 100, 14, help="How many days of price history to use. Shorter = more sensitive to recent moves.")
            buy_t = st.slider("Buy Threshold (Oversold)", 1, 49, 30, help="Buy when RSI falls below this level. Default 30 = standard oversold zone.")
            sell_t = st.slider("Sell Threshold (Overbought)", 51, 99, 70, help="Sell when RSI rises above this level. Default 70 = standard overbought zone.")
            params = RSIParams(indicator="RSI", period=period, buy_threshold=float(buy_t), sell_threshold=float(sell_t))

        elif indicator_choice == "SMA_CROSSOVER":
            fast = st.slider("Fast Window (days)", 2, 50, 10, help="The shorter, faster-reacting moving average.")
            slow = st.slider("Slow Window (days)", 10, 200, 50, help="The longer, slower-reacting moving average.")
            if fast >= slow:
                st.error("Fast window must be smaller than slow window.")
                params = None
            else:
                params = SMACrossoverParams(indicator="SMA_CROSSOVER", fast_window=fast, slow_window=slow)

        elif indicator_choice == "BOLLINGER_BANDS":
            period = st.slider("Period", 5, 100, 20, help="The moving average period used to calculate the band centerline.")
            std_dev = st.slider("Std Dev Multiplier", 1.0, 5.0, 2.0, step=0.5, help="How wide the bands are. Higher = fewer signals, lower = more signals.")
            params = BollingerBandsParams(indicator="BOLLINGER_BANDS", period=period, std_dev=std_dev)

        elif indicator_choice == "MACD":
            fast_p = st.slider("Fast EMA Period", 2, 50, 12, help="Short-term exponential moving average.")
            slow_p = st.slider("Slow EMA Period", 5, 100, 26, help="Long-term exponential moving average. Must be greater than Fast.")
            sig_p = st.slider("Signal Period", 2, 50, 9, help="Smoothing applied to the MACD line to produce the signal line.")
            if fast_p >= slow_p:
                st.error("Fast period must be smaller than slow period.")
                params = None
            else:
                params = MACDParams(indicator="MACD", fast_period=fast_p, slow_period=slow_p, signal_period=sig_p)

        elif indicator_choice == "ATR_TRAILING":
            period = st.slider("ATR Period", 2, 50, 14, help="How many days to use for measuring volatility. Higher = smoother, less reactive.")
            multiplier = st.slider("ATR Multiplier", 1.0, 10.0, 3.0, step=0.5, help="How wide to set the trailing stop. Larger = stop is further away, fewer whipsaws but bigger potential loss.")
            ma_window = st.slider("Trend MA Window", 5, 100, 20, help="Moving average for trend direction filter. Buy when price is above this MA.")
            params = ATRTrailingParams(indicator="ATR_TRAILING", period=period, multiplier=multiplier, ma_window=ma_window)

        else:
            params = None

        tp = st.slider(
            "Take Profit %", 0.1, 20.0, 5.0, step=0.5,
            help="Automatically sell if the trade gains this % from your entry price. Protects profits."
        )
        sl = st.slider(
            "Stop Loss %", 0.1, 20.0, 5.0, step=0.5,
            help="Automatically sell if the trade loses this % from your entry price. Limits losses."
        )

        if st.button("Set Strategy", use_container_width=True):
            if params is not None:
                try:
                    schema = StrategySchema(
                        ticker=ticker_input.strip().upper(),
                        strategy_params=params,
                        take_profit_pct=tp,
                        stop_loss_pct=sl,
                    )
                    st.session_state["schema"] = schema
                    st.success(f"Strategy set: **{indicator_choice}** on **{schema.ticker}**")
                except Exception as e:
                    st.error(f"Validation error: {e}")

    # --- Active Strategy Display ---
    st.markdown("---")
    if "schema" in st.session_state:
        s = st.session_state["schema"]
        st.markdown(
            f"<div class='ql-sidebar-strategy'>"
            f"<div style='font-size:9px;font-weight:700;letter-spacing:0.12em;"
            f"text-transform:uppercase;color:#3b82f6;margin-bottom:4px'>Active Strategy</div>"
            f"<div style='font-size:13px;font-weight:600;color:#eaf0fb'>"
            f"{s.strategy_params.indicator} — {s.ticker}</div>"
            f"<div style='font-size:10.5px;color:#8899b4;margin-top:2px'>"
            f"SL {s.stop_loss_pct}% &nbsp;|&nbsp; TP {s.take_profit_pct}%</div>"
            f"</div>",
            unsafe_allow_html=True,
        )
        with st.expander("View Parameters", expanded=False):
            st.json(s.model_dump())
    else:
        st.info("No strategy active. Use the builder above or load a blueprint from Strategy Lab.")

    # --- Strategy Save / Export / Import ---
    st.markdown("---")
    st.markdown("### Strategy I/O")

    import json as _json

    io_col1, io_col2 = st.columns(2)
    with io_col1:
        if st.button("Save to Session", use_container_width=True, key="sb_save",
                     help="Save the current strategy as a named checkpoint in this session"):
            if "schema" in st.session_state:
                saved = st.session_state.get("saved_strategies", [])
                s = st.session_state["schema"]
                entry = {"name": f"{s.strategy_params.indicator} — {s.ticker}", "schema": s.model_dump()}
                saved.append(entry)
                st.session_state["saved_strategies"] = saved
                st.success(f"Saved: {entry['name']}")
            else:
                st.warning("No active strategy to save.")

    with io_col2:
        if "schema" in st.session_state:
            schema_json = _json.dumps(st.session_state["schema"].model_dump(), indent=2)
            st.download_button(
                label="Export JSON",
                data=schema_json,
                file_name=f"strategy_{st.session_state['schema'].ticker}_{st.session_state['schema'].strategy_params.indicator}.json",
                mime="application/json",
                use_container_width=True,
                key="sb_export",
                help="Download the active strategy as a JSON file for sharing or documentation",
            )
        else:
            st.button("Export JSON", disabled=True, use_container_width=True, key="sb_export_dis")

    # Saved session strategies
    if st.session_state.get("saved_strategies"):
        with st.expander(f"Saved Strategies ({len(st.session_state['saved_strategies'])})", expanded=False):
            for i, entry in enumerate(st.session_state["saved_strategies"]):
                c1, c2 = st.columns([3, 1])
                c1.markdown(f"**{entry['name']}**")
                if c2.button("Load", key=f"load_saved_{i}"):
                    try:
                        restored = StrategySchema.model_validate(entry["schema"])
                        st.session_state["schema"] = restored
                        st.success(f"Loaded: {entry['name']}")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Load failed: {e}")

    # Import from file
    uploaded = st.file_uploader(
        "Import Strategy (JSON)",
        type=["json"],
        key="sb_import",
        help="Upload a previously exported strategy JSON file",
        label_visibility="visible",
    )
    if uploaded is not None:
        try:
            raw = _json.loads(uploaded.read())
            imported = StrategySchema.model_validate(raw)
            st.session_state["schema"] = imported
            for stale in ["bt_portfolio", "bt_metrics", "bt_price_data", "bt_analysis", "bt_suggestions"]:
                st.session_state.pop(stale, None)
            st.success(f"Strategy imported: {imported.strategy_params.indicator} on {imported.ticker}")
            st.rerun()
        except Exception as e:
            st.error(f"Import failed — invalid or malformed JSON: {e}")

    st.markdown("---")
    glossary_expander()



# ============================================================
# Main Content — Tabs
# ============================================================
tab_lab, tab_backtest, tab_screener, tab_optimizer, tab_wf, tab_examples = st.tabs([
    "Strategy Lab",
    "Backtest",
    "Screener",
    "Optimiser",
    "Walk-Forward",
    "Research Library",
])

schema: StrategySchema | None = st.session_state.get("schema")

_health_icons = {"pass": "pass", "warn": "warn", "fail": "fail", "info": "info"}


# ============================================================
# TAB 0 — Strategy Lab (NEW)
# ============================================================
with tab_lab:
    st.subheader("Strategy Lab — Build Your Strategy")
    st.markdown(
        "New to algorithmic trading? This is your starting point. "
        "Answer a few questions or pick a ready-made blueprint — "
        "we'll handle the technical setup for you."
    )

    lab_mode = st.radio(
        "How would you like to start?",
        ["Answer Questions (Hypothesis Builder)", "Pick a Template (Blueprint Library)"],
        horizontal=True,
        key="lab_mode",
    )

    new_schema = None
    if lab_mode == "Answer Questions (Hypothesis Builder)":
        with st.expander("How does this work?", expanded=False):
            st.markdown("""
**You don't need to know what RSI or MACD means.**

Just tell us:
1. What you *believe* about the stock
2. How long you'd hold a position
3. How much loss you can stomach on one trade

We'll translate your belief into a properly configured strategy — ready to backtest in one click.
            """)
        new_schema = render_hypothesis_builder()
    else:
        with st.expander("How does this work?", expanded=False):
            st.markdown("""
**Blueprints are proven strategy templates with built-in explanations.**

- Each blueprint tells you *why* it works and *when* it doesn't
- Load any blueprint and it becomes your active strategy
- Head to the **Backtest** tab to see how it would have performed
            """)
        new_schema = render_blueprint_library()

    if new_schema is not None:
        st.session_state["schema"] = new_schema
        st.info("Strategy loaded. Head to the **Backtest** tab to test it.")

    # ── Health Check panel ──────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### Strategy Health Check")
    st.caption(
        "Run a pre-flight check before backtesting. "
        "We scan for technical parameter issues AND fundamental stock health problems."
    )

    active_schema = st.session_state.get("schema")
    if active_schema is None:
        st.info("Build or load a strategy above to run a health check.")
    else:
        st.markdown(
            f"**Checking:** `{active_schema.strategy_params.indicator}` on `{active_schema.ticker}`"
        )
        if st.button("Run Full Health Check", type="primary", key="lab_health_run"):
            with st.spinner("Fetching data and running checks..."):
                try:
                    hc_price_data = fetch_stock_data(active_schema.ticker, period="1y")
                except Exception:
                    hc_price_data = None

            # Technical checks
            st.markdown("#### Technical Parameter Checks")
            tech_checks = run_health_checks(active_schema, hc_price_data)
            for chk in tech_checks:
                icon = _health_icons.get(chk.status, "ℹ️")
                msg = f"{icon} **{chk.name}** — {chk.message}"
                detail = f"\n\n{chk.detail}" if chk.detail else ""
                if chk.status == "pass":
                    st.success(msg)
                elif chk.status == "warn":
                    st.warning(msg + detail)
                elif chk.status == "fail":
                    st.error(msg + detail)
                else:
                    st.info(msg)

            # Fundamental checks
            st.markdown("#### Fundamental Health Checks")
            st.caption(
                "Basic financial rules: if a company has these issues, "
                "the stock may keep declining regardless of technical signals."
            )
            fund_checks = analyse_fundamentals(active_schema.ticker)
            for chk in fund_checks:
                icon = _health_icons.get(chk.status, "ℹ️")
                label = f"{icon} **{chk.name}** `{chk.value}` — {chk.explanation}"
                if chk.status == "pass":
                    st.success(label)
                elif chk.status == "fail":
                    st.error(label)
                elif chk.status == "warn":
                    st.warning(label)
                else:
                    st.info(label)

            # Overall verdict
            fails = [c for c in tech_checks if c.status == "fail"]
            warns = [c for c in tech_checks if c.status == "warn"]
            fund_fails = [c for c in fund_checks if c.status == "fail"]
            total_issues = len(fails) + len(fund_fails)
            st.markdown("---")
            if total_issues > 0:
                st.error(
                    f"**{total_issues} critical issue(s) found.** "
                    "Fix these before running a backtest or the results will be misleading."
                )
            elif warns:
                st.warning(
                    f"**{len(warns)} warning(s) found.** "
                    "The backtest will run, but review these before trusting the results."
                )
            else:
                st.success("✅ **All checks passed!** Head to the Backtest tab.")


# ============================================================
# TAB 1 — Backtest
# ============================================================

with tab_backtest:
    st.subheader("Strategy Backtest")

    with st.expander("What is a Backtest?", expanded=False):
        st.markdown("""
A **backtest** simulates how your trading strategy would have performed on **past market data**.

Think of it as a "time machine" — you pick a strategy and a stock, and the app replays the last 1–5 years,
executing every buy/sell signal automatically and tracking your profit/loss along the way.

> !! **Important:** Past performance does **not** guarantee future results. A backtest that looks too perfect 
> is usually a sign of **overfitting** — use the Walk-Forward tab to test for this.
""")

    if schema is None:
        st.info("Build or generate a strategy in the sidebar to get started.")
    else:
        indicator_guide(schema.strategy_params.indicator)

        period = period_selector(key="bt_period")

        if st.button("Run Backtest", type="primary"):
            with st.spinner(f"Fetching data and running backtest for {schema.ticker}..."):
                try:
                    price_data = fetch_stock_data(schema.ticker, period=period)
                    portfolio = run_backtest(schema, price_data)
                    st.session_state["bt_portfolio"] = portfolio
                    st.session_state["bt_price_data"] = price_data
                    st.session_state["bt_metrics"] = compute_metrics(portfolio)
                except Exception as e:
                    st.error(f"Backtest failed: {e}")

        if "bt_portfolio" in st.session_state:
            portfolio = st.session_state["bt_portfolio"]
            metrics = st.session_state["bt_metrics"]
            price_data = st.session_state["bt_price_data"]

            # Core Metrics Row
            st.markdown("#### Core Performance")
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                metric_card("Total Return (%)", metrics.get("Total Return (%)", 0.0))
            with c2:
                metric_card("Win Rate (%)", metrics.get("Win Rate (%)", 0.0))
            with c3:
                metric_card("Max Drawdown (%)", metrics.get("Max Drawdown (%)", 0.0))
            with c4:
                metric_card("Total Trades", metrics.get("Total Trades", 0))

            # Risk Metrics Row
            st.markdown("#### Risk-Adjusted Performance")
            c5, c6, c7, c8 = st.columns(4)
            with c5:
                metric_card("Sharpe Ratio", metrics.get("Sharpe Ratio", "N/A"))
            with c6:
                metric_card("Sortino Ratio", metrics.get("Sortino Ratio", "N/A"))
            with c7:
                metric_card("Calmar Ratio", metrics.get("Calmar Ratio", "N/A"))
            with c8:
                metric_card("Profit Factor", metrics.get("Profit Factor", "N/A"))

            # Trade Quality Row
            st.markdown("#### Trade Quality")
            c9, c10, c11 = st.columns(3)
            with c9:
                metric_card("Avg Win (£)", metrics.get("Avg Win (£)", "N/A"))
            with c10:
                metric_card("Avg Loss (£)", metrics.get("Avg Loss (£)", "N/A"))
            with c11:
                metric_card("Max Drawdown Duration (days)", metrics.get("Max Drawdown Duration (days)", "N/A"))

            st.markdown("---")

            # ── Score Card ────────────────────────────────────────────────
            section_header("Performance Score")
            scorecard = compute_scorecard(metrics)
            scorecard_display(
                grade=scorecard["grade"],
                overall=scorecard["overall_score"],
                components=scorecard["component_scores"],
                verdict=scorecard["verdict"],
            )


            # ── AI Analysis + Improvement Loop ────────────────────────────
            st.markdown("---")
            st.markdown("#### AI Analysis & Improvement Loop")
            ai_col1, ai_col2 = st.columns(2)
            with ai_col1:
                if st.button("Analyse Results", use_container_width=True, key="bt_analyze"):
                    with st.spinner("AI is reviewing the backtest..."):
                        try:
                            analysis = analyze_backtest(schema, metrics)
                            st.session_state["bt_analysis"] = analysis
                        except Exception as e:
                            st.error(f"Analysis error: {e}")
            with ai_col2:
                if st.button("Suggest Improvements", use_container_width=True, type="primary", key="bt_improve"):
                    with st.spinner("AI is generating actionable fixes..."):
                        try:
                            suggestions = suggest_improvements(schema, metrics)
                            st.session_state["bt_suggestions"] = suggestions
                        except Exception as e:
                            st.error(f"Improvement error: {e}")

            if "bt_analysis" in st.session_state:
                st.info(st.session_state["bt_analysis"])

            if "bt_suggestions" in st.session_state and st.session_state["bt_suggestions"]:
                st.markdown("**Suggested Fixes:**")
                for i, sug in enumerate(st.session_state["bt_suggestions"]):
                    with st.container(border=True):
                        fix_c1, fix_c2 = st.columns([3, 1])
                        with fix_c1:
                            st.markdown(f"**Fix {i+1}: {sug.get('title', 'Parameter Tweak')}**")
                            st.caption(sug.get("explanation", ""))
                            old_v = sug.get("old_value")
                            new_v = sug.get("new_value")
                            p_key = sug.get("param_key", "")
                            st.markdown(f"`{p_key}`: {old_v} → **{new_v}**")
                        with fix_c2:
                            if st.button(f"Apply Fix {i+1}", key=f"apply_fix_{i}", type="primary"):
                                try:
                                    target = sug.get("target", "strategy_params")
                                    current = st.session_state["schema"]
                                    if target == "schema":
                                        updated = current.model_copy(update={p_key: new_v})
                                    else:
                                        old_params = current.strategy_params.model_dump()
                                        old_params[p_key] = new_v
                                        ParamsClass = type(current.strategy_params)
                                        new_params_obj = ParamsClass(**old_params)
                                        updated = current.model_copy(update={"strategy_params": new_params_obj})
                                    st.session_state["schema"] = updated
                                    for stale_key in ["bt_portfolio", "bt_metrics", "bt_price_data", "bt_analysis", "bt_suggestions"]:
                                        st.session_state.pop(stale_key, None)
                                    st.success("Fix applied. Click 'Run Backtest' to see the improvement.")
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Could not apply fix: {e}")

            # Chart
            section_header("Trade Visualisation")
            fig = create_backtest_chart(portfolio, price_data)
            st.plotly_chart(fig, width="stretch")

            # ── Export Results ────────────────────────────────────────────
            st.markdown("---")
            section_header("Export Results")
            st.caption(
                "Download backtest outputs for documentation, sharing, or further analysis "
                "in Excel or Python."
            )

            scorecard_for_export = compute_scorecard(metrics)
            ai_text = st.session_state.get("bt_analysis")
            ticker_slug = schema.ticker.replace(".", "_")
            ind_slug    = schema.strategy_params.indicator

            ex1, ex2, ex3, ex4, ex5 = st.columns(5)

            with ex1:
                st.download_button(
                    label="Metrics (CSV)",
                    data=build_metrics_csv(metrics, schema),
                    file_name=f"{ticker_slug}_{ind_slug}_metrics.csv",
                    mime="text/csv",
                    use_container_width=True,
                    key="dl_metrics_csv",
                    help="All 12 performance metrics as a CSV spreadsheet",
                )
            with ex2:
                st.download_button(
                    label="Trade Log (CSV)",
                    data=build_trade_log_csv(portfolio, schema),
                    file_name=f"{ticker_slug}_{ind_slug}_trades.csv",
                    mime="text/csv",
                    use_container_width=True,
                    key="dl_trades_csv",
                    help="Every executed buy and sell with date, price, and size",
                )
            with ex3:
                st.download_button(
                    label="Equity Curve (CSV)",
                    data=build_equity_csv(portfolio),
                    file_name=f"{ticker_slug}_{ind_slug}_equity.csv",
                    mime="text/csv",
                    use_container_width=True,
                    key="dl_equity_csv",
                    help="Daily portfolio value from start to end of the backtest period",
                )
            with ex4:
                st.download_button(
                    label="Full Report (JSON)",
                    data=build_json_report(schema, metrics, portfolio, scorecard_for_export, ai_text),
                    file_name=f"{ticker_slug}_{ind_slug}_report.json",
                    mime="application/json",
                    use_container_width=True,
                    key="dl_report_json",
                    help="Complete structured report: strategy, metrics, scorecard, trade log, and AI analysis in a single JSON file",
                )
            with ex5:
                st.download_button(
                    label="Chart (HTML)",
                    data=build_chart_html(fig),
                    file_name=f"{ticker_slug}_{ind_slug}_chart.html",
                    mime="text/html",
                    use_container_width=True,
                    key="dl_chart_html",
                    help="Self-contained interactive Plotly chart — open in any browser, no internet required",
                )




# ============================================================
# TAB 2 — Screener
# ============================================================
with tab_screener:
    st.subheader("Multi-Asset Screener")

    with st.expander(" What does the Screener do?", expanded=False):
        st.markdown("""
The **Screener** runs your active strategy across **multiple stocks at once** and ranks them by performance.

**Use case:** You have a strategy you like (e.g., RSI on UK energy stocks) but you're not sure which 
specific ticker responds to it best. Enter several tickers and the screener finds the winners.

**How to use:**
1. Build a strategy in the sidebar (any ticker — it will be overridden for each screened ticker)
2. Enter a comma-separated list of tickers below
3. Click **Run Screener**
""")

    if schema is None:
        st.info("Build a strategy in the sidebar first.")
    else:
        tickers_input = st.text_input(
            "Tickers to Screen (comma-separated)",
            value="BP.L, SHEL.L, AZN.L, HSBA.L, VOD.L",
            help="Enter stock symbols separated by commas. UK stocks need the '.L' suffix (e.g., BP.L). US stocks use plain symbols (AAPL, MSFT)."
        )
        period = period_selector(key="sc_period")

        if st.button(" Run Screener", type="primary"):
            tickers = [t.strip().upper() for t in tickers_input.split(",") if t.strip()]
            if len(tickers) < 2:
                st.warning("Enter at least 2 tickers to screen.")
            else:
                with st.spinner(f"Fetching data and screening {len(tickers)} tickers..."):
                    try:
                        price_map = fetch_multiple_tickers(tuple(tickers), period=period)
                        results_df = run_screener(tickers, schema, price_map)
                        st.session_state["screener_df"] = results_df
                    except Exception as e:
                        st.error(f"Screener error: {e}")

    if "screener_df" in st.session_state:
        df = st.session_state["screener_df"]
        valid = df[df["Error"].isna()].copy()
        invalid = df[df["Error"].notna()].copy()

        if not valid.empty:
            st.markdown("#### Results Ranked by Total Return")
            fig = create_screener_chart(valid)
            st.plotly_chart(fig, width="stretch")

            st.markdown("#### Full Results Table")
            display_cols = ["Ticker", "Total Return (%)", "Win Rate (%)", "Max Drawdown (%)", "Total Trades"]
            st.dataframe(
                valid[display_cols].style.format({
                    "Total Return (%)": "{:.2f}%",
                    "Win Rate (%)": "{:.1f}%",
                    "Max Drawdown (%)": "{:.2f}%",
                }).background_gradient(
                    subset=["Total Return (%)"], cmap="RdYlGn"
                ),
                use_container_width=True,
            )

        if not invalid.empty:
            st.warning(f"Could not fetch data for: {', '.join(invalid['Ticker'].tolist())}")


# ============================================================
# TAB 3 — Optimizer
# ============================================================
with tab_optimizer:
    st.subheader("Parameter Optimizer (Grid Search)")

    with st.expander("What is Parameter Optimisation?", expanded=False):
        st.markdown("""
**Parameter Optimisation** (also called Grid Search) systematically tests **many combinations** of strategy parameters 
and tells you which one historically performed best.

**Example:** Instead of manually trying RSI period=10, then 11, then 12... the optimizer tests all of them at once.

**Use case:** You believe RSI works for BP.L, but you're unsure of the ideal period and thresholds. 
The heatmap shows you which combination generated the best return.

>!! **Overfitting Warning:** The best parameters on historical data may not be the best going forward.
> Always validate optimised parameters using the **Walk-Forward** tab.
""")

    if schema is None:
        st.info("Build a strategy in the sidebar first.")
    elif schema.strategy_params.indicator not in ["RSI", "SMA_CROSSOVER", "BOLLINGER_BANDS", "MACD"]:
        st.warning("Optimisation currently supports RSI, SMA Crossover, Bollinger Bands, and MACD strategies.")
    else:
        indicator = schema.strategy_params.indicator
        st.markdown(f"**Optimising:** `{indicator}` on `{schema.ticker}`")

        period = period_selector(key="opt_period")

        # Build parameter grid UI based on indicator
        param_grid = {}
        x_param, y_param = None, None

        if indicator == "RSI":
            col1, col2 = st.columns(2)
            with col1:
                p_min = st.number_input("Period — Min", min_value=2, max_value=50, value=8, step=1,
                                        help="Minimum RSI period to test.")
                p_max = st.number_input("Period — Max", min_value=3, max_value=100, value=20, step=1,
                                        help="Maximum RSI period to test.")
                p_step = st.number_input("Period — Step", min_value=1, max_value=10, value=2, step=1,
                                         help="Increment between tested values.")
            with col2:
                bt_min = st.number_input("Buy Threshold — Min", min_value=1, max_value=40, value=25, step=1,
                                         help="Minimum oversold threshold to test.")
                bt_max = st.number_input("Buy Threshold — Max", min_value=2, max_value=49, value=40, step=1,
                                         help="Maximum oversold threshold to test.")
                bt_step = st.number_input("Buy Threshold — Step", min_value=1, max_value=5, value=5, step=1,
                                          help="Increment between tested buy thresholds.")

            param_grid = {
                "period": list(range(int(p_min), int(p_max) + 1, int(p_step))),
                "buy_threshold": list(range(int(bt_min), int(bt_max) + 1, int(bt_step))),
            }
            x_param, y_param = "period", "buy_threshold"

        elif indicator == "SMA_CROSSOVER":
            col1, col2 = st.columns(2)
            with col1:
                fw_min = st.number_input("Fast Window — Min", 2, 30, 5, step=1)
                fw_max = st.number_input("Fast Window — Max", 3, 50, 15, step=1)
                fw_step = st.number_input("Fast Window — Step", 1, 5, 5, step=1)
            with col2:
                sw_min = st.number_input("Slow Window — Min", 10, 100, 30, step=5)
                sw_max = st.number_input("Slow Window — Max", 20, 200, 60, step=5)
                sw_step = st.number_input("Slow Window — Step", 1, 10, 10, step=1)

            param_grid = {
                "fast_window": list(range(int(fw_min), int(fw_max) + 1, int(fw_step))),
                "slow_window": list(range(int(sw_min), int(sw_max) + 1, int(sw_step))),
            }
            x_param, y_param = "fast_window", "slow_window"

        elif indicator == "BOLLINGER_BANDS":
            col1, col2 = st.columns(2)
            with col1:
                p_min = st.number_input("Period — Min", 5, 50, 10, step=1)
                p_max = st.number_input("Period — Max", 6, 100, 30, step=1)
                p_step = st.number_input("Period — Step", 1, 10, 5, step=1)
            with col2:
                std_opts = st.multiselect("Std Dev Multiplier values", [1.0, 1.5, 2.0, 2.5, 3.0], default=[1.5, 2.0, 2.5])

            param_grid = {
                "period": list(range(int(p_min), int(p_max) + 1, int(p_step))),
                "std_dev": std_opts if std_opts else [2.0],
            }
            x_param, y_param = "period", "std_dev"

        elif indicator == "MACD":
            col1, col2 = st.columns(2)
            with col1:
                fp_min = st.number_input("Fast Period — Min", 2, 20, 8, step=1)
                fp_max = st.number_input("Fast Period — Max", 3, 50, 16, step=1)
                fp_step = st.number_input("Fast Period — Step", 1, 5, 4, step=1)
            with col2:
                sp_min = st.number_input("Slow Period — Min", 10, 50, 20, step=1)
                sp_max = st.number_input("Slow Period — Max", 15, 100, 32, step=1)
                sp_step = st.number_input("Slow Period — Step", 1, 10, 6, step=1)

            param_grid = {
                "fast_period": list(range(int(fp_min), int(fp_max) + 1, int(fp_step))),
                "slow_period": list(range(int(sp_min), int(sp_max) + 1, int(sp_step))),
            }
            x_param, y_param = "fast_period", "slow_period"

        combinations = 1
        for v in param_grid.values():
            combinations *= len(v)
        st.caption(f"🔢 This grid will test **{combinations} combinations**.")

        if st.button("▶️ Run Optimisation", type="primary"):
            if combinations > 200:
                st.warning(f"{combinations} combinations is a large grid — this may take a minute.")
            with st.spinner(f"Running {combinations} backtests..."):
                try:
                    price_data = fetch_stock_data(schema.ticker, period=period)
                    results_df = optimize_strategy(schema, price_data, param_grid)
                    st.session_state["opt_results"] = results_df
                    st.session_state["opt_params"] = (x_param, y_param)
                except Exception as e:
                    st.error(f"Optimisation error: {e}")

    if "opt_results" in st.session_state and st.session_state["opt_results"] is not None:
        results_df = st.session_state["opt_results"]
        x_param, y_param = st.session_state["opt_params"]

        if not results_df.empty:
            st.markdown("#### Optimisation Heatmap")
            fig = create_optimization_heatmap(results_df, x_param, y_param)
            st.plotly_chart(fig, width="stretch")

            st.markdown("#### Top 10 Parameter Combinations")
            st.dataframe(
                results_df.head(10).style.format({
                    "Return (%)": "{:.2f}%",
                    "Win Rate (%)": "{:.1f}%",
                    "Max DD (%)": "{:.2f}%",
                }).background_gradient(subset=["Return (%)"], cmap="RdYlGn"),
                use_container_width=True,
            )

            best = results_df.iloc[0]
            st.success(
                f"**Best parameters:** {dict(zip([x_param, y_param], [best[x_param], best[y_param]]))} "
                f"→ Return: **{best['Return (%)']:.2f}%** | Win Rate: {best['Win Rate (%)']:.1f}% | Trades: {int(best['Trades'])}"
            )
        else:
            st.warning("No valid results returned. Try widening your parameter ranges.")


# ============================================================
# TAB 4 — Walk-Forward
# ============================================================
with tab_wf:
    st.subheader("Walk-Forward Validation")

    with st.expander("Why Walk-Forward? (Anti-Overfitting)", expanded=False):
        st.markdown("""
**Walk-Forward Analysis** is how professional quants test if a strategy is genuinely good or just 
"got lucky" on historical data.

**The problem:** A strategy can look amazing on past data simply because its parameters were 
*tuned* to that exact data. This is called **overfitting**.

**The solution:** Walk-Forward splits the data into sequential "folds":
- **Training set (70%):** The strategy "learns" on this data (or in our case, is applied to it)
- **Test set (30%):** The strategy is applied to data it *never saw during training*

If the strategy performs consistently across multiple test folds, it has genuine predictive power.
If it only works on the training set and collapses on the test set, it's overfitted.

> 🎯 **Look for:** Consistent positive test returns across all folds. 
> A strategy with 5/5 positive test folds is much more trustworthy than one with 1/5.
""")

    if schema is None:
        st.info("Build a strategy in the sidebar first.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            n_splits = st.slider(
                "Number of Folds",
                min_value=2, max_value=10, value=5,
                help="How many time periods to split the data into. More folds = more rigorous test, but each fold is shorter."
            )
        with col2:
            train_pct = st.slider(
                "Training Split (%)",
                min_value=50, max_value=85, value=70,
                help="What % of each fold to use for training. The remaining % becomes the test period."
            )

        period = period_selector(key="wf_period")

        if st.button("Run Walk-Forward Analysis", type="primary"):
            with st.spinner(f"Running {n_splits}-fold walk-forward analysis..."):
                try:
                    price_data = fetch_stock_data(schema.ticker, period=period)
                    fold_metrics, equity_curves = walk_forward_backtest(
                        schema, price_data,
                        n_splits=n_splits,
                        train_pct=train_pct / 100.0,
                    )
                    st.session_state["wf_metrics"] = fold_metrics
                    st.session_state["wf_curves"] = equity_curves
                except Exception as e:
                    st.error(f"Walk-forward error: {e}")

    if "wf_metrics" in st.session_state and st.session_state["wf_metrics"]:
        fold_metrics = st.session_state["wf_metrics"]
        equity_curves = st.session_state["wf_curves"]

        section_header("Out-of-Sample Equity Curves")
        if equity_curves:
            fig = create_walk_forward_chart(equity_curves)
            st.plotly_chart(fig, width="stretch")

        section_header("Fold Summary")
        folds_df = pd.DataFrame(fold_metrics)

        # Detect and warn about low-trade folds before displaying the table
        low_n_folds = folds_df[folds_df.get("Low Trade Warning", False) == True] if "Low Trade Warning" in folds_df.columns else pd.DataFrame()
        if not low_n_folds.empty:
            fold_nums = ", ".join(str(int(r)) for r in low_n_folds["Fold"])
            st.warning(
                f"**Low Trade Count — Fold(s) {fold_nums}:** These folds had fewer than 3 out-of-sample trades. "
                f"With so few data points, the win/loss result is not statistically meaningful — a strategy can "
                f"look profitable or unprofitable by chance alone. Consider using a longer data period (5+ years) "
                f"or testing on a shorter timeframe (e.g., 4H bars) to generate more trades per fold."
            )

        # Drop internal flag column before display
        display_df = folds_df.drop(columns=["Low Trade Warning"], errors="ignore")

        positive_tests = (display_df["Test Return (%)"] > 0).sum()
        total_folds    = len(display_df)

        st.dataframe(
            display_df.style.format({
                "Train Return (%)":  "{:.2f}%",
                "Test Return (%)":   "{:.2f}%",
                "Test Win Rate (%)": "{:.1f}%",
            }).applymap(
                lambda v: "color: #10b981" if isinstance(v, float) and v > 0 else
                          "color: #f43f5e" if isinstance(v, float) and v < 0 else "",
                subset=["Test Return (%)"],
            ),
            use_container_width=True,
        )

        # Verdict
        section_header("Verdict")
        pct_positive = positive_tests / total_folds * 100
        total_test_trades = int(display_df["Test Trades"].sum()) if "Test Trades" in display_df.columns else 0

        if pct_positive >= 80:
            st.success(
                f"**{positive_tests}/{total_folds} test folds profitable ({pct_positive:.0f}%).** "
                f"Strong out-of-sample consistency — this strategy generalises beyond its training data."
            )
        elif pct_positive >= 50:
            st.warning(
                f"**{positive_tests}/{total_folds} test folds profitable ({pct_positive:.0f}%).** "
                f"Mixed results. Consider optimising parameters or extending the data period to 5+ years."
            )
        else:
            st.error(
                f"**Only {positive_tests}/{total_folds} test folds profitable ({pct_positive:.0f}%).** "
                f"Evidence of overfitting — the strategy performs well in-sample but fails on unseen data. "
                f"Revisit the parameters or try a different indicator."
            )

        if total_test_trades < 10:
            st.info(
                f"**Total out-of-sample trades across all folds: {total_test_trades}.** "
                f"This is a small sample. Interpret the verdict with caution — fewer than 10 total trades "
                f"is insufficient to draw statistically reliable conclusions about strategy robustness."
            )




# ============================================================
# TAB 5 — Strategy Examples Library
# ============================================================
with tab_examples:
    st.subheader(" Strategy Examples Library")
    st.markdown(
        "A curated set of real strategies — some that tend to **work well**, "
        "and some that **demonstrate common beginner mistakes**. "
        "Each one runs on live market data so you can see exactly what would have happened."
    )

    with st.expander(" How to use this library", expanded=False):
        st.markdown("""
**This is the best place to start if you're new to algorithmic trading.**

1. Browse the examples below — read the story and understand *why* the strategy is expected to succeed or fail
2. Click ** Load & Run Live Backtest** on any example
3. The app will fetch real market data and simulate the strategy — you'll see actual results
4. Read the **💡 Lesson** at the bottom of each result — it explains what the numbers mean

> Start with the **Success Stories** to understand what a working strategy looks like.  
> Then read the **Cautionary Tales** to learn the mistakes every beginner makes.
""")

    # --- Split into two sections: Success | Cautionary ---
    success_examples = [e for e in EXAMPLES if e["badge_color"] == "green"]
    cautionary_examples = [e for e in EXAMPLES if e["badge_color"] == "red"]

    # ---- SUCCESS STORIES ----
    st.markdown("## Success Stories")
    st.caption("These strategies are designed for the assets they target and tend to produce consistent results.")

    for example in success_examples:
        ex_id = example["id"]
        with st.container(border=True):
            # Header
            col_badge, col_diff = st.columns([3, 1])
            with col_badge:
                st.markdown(f"### {example['name']}")
                st.caption(f"*{example['subtitle']}*")
            with col_diff:
                st.markdown(f"**{example['badge']}**")
                st.caption(example["difficulty"])

            # Metadata row
            m1, m2, m3 = st.columns(3)
            m1.info(f" **Asset:** {example['ticker_display']}")
            m2.info(f" **Best Market:** {example['market_condition']}")
            m3.info(f" **Indicator:** `{example['schema'].strategy_params.indicator}`")

            # Story
            st.markdown(example["story"])

            # Parameters quick-view
            with st.expander(" Strategy Parameters"):
                params = example["schema"].strategy_params.model_dump()
                params["take_profit_pct"] = example["schema"].take_profit_pct
                params["stop_loss_pct"] = example["schema"].stop_loss_pct
                st.json(params)

            # Load & Run button
            run_key = f"run_{ex_id}"
            result_key = f"result_{ex_id}"

            if st.button(f" Load & Run Live Backtest — {example['schema'].ticker}", key=run_key, type="primary"):
                with st.spinner(f"Fetching live data and running backtest for {example['schema'].ticker}..."):
                    try:
                        price_data = fetch_stock_data(example["schema"].ticker, period="1y")
                        portfolio = run_backtest(example["schema"], price_data)
                        metrics = compute_metrics(portfolio)
                        st.session_state[result_key] = {
                            "portfolio": portfolio,
                            "price_data": price_data,
                            "metrics": metrics,
                        }
                        # Also load into main schema slot for further exploration
                        st.session_state["schema"] = example["schema"]
                    except Exception as e:
                        st.error(f"Error running backtest: {e}")

            # Results (if run)
            if result_key in st.session_state:
                res = st.session_state[result_key]
                metrics = res["metrics"]
                portfolio = res["portfolio"]
                price_data = res["price_data"]

                st.markdown("##### Results")
                rc1, rc2, rc3, rc4 = st.columns(4)
                with rc1:
                    metric_card("Total Return (%)", metrics.get("Total Return (%)", 0.0))
                with rc2:
                    metric_card("Win Rate (%)", metrics.get("Win Rate (%)", 0.0))
                with rc3:
                    metric_card("Sharpe Ratio", metrics.get("Sharpe Ratio", "N/A"))
                with rc4:
                    metric_card("Total Trades", metrics.get("Total Trades", 0))

                fig = create_backtest_chart(portfolio, price_data)
                st.plotly_chart(fig, width="stretch")

                st.success(example["lesson"])

            st.markdown("---")

    # ---- CAUTIONARY TALES ----
    st.markdown("## Cautionary Tales")
    st.caption("These strategies demonstrate common beginner mistakes. Run them to see what failure actually looks like in the numbers.")

    for example in cautionary_examples:
        ex_id = example["id"]
        with st.container(border=True):
            # Header
            col_badge, col_diff = st.columns([3, 1])
            with col_badge:
                st.markdown(f"### {example['name']}")
                st.caption(f"*{example['subtitle']}*")
            with col_diff:
                st.markdown(f"**{example['badge']}**")
                st.caption(example["difficulty"])

            # Metadata row
            m1, m2, m3 = st.columns(3)
            m1.warning(f" **Asset:** {example['ticker_display']}")
            m2.warning(f" **Market:** {example['market_condition']}")
            m3.warning(f" **Indicator:** `{example['schema'].strategy_params.indicator}`")

            # Story
            st.markdown(example["story"])

            # Parameters quick-view
            with st.expander(" Strategy Parameters (showing the mistake)"):
                params = example["schema"].strategy_params.model_dump()
                params["take_profit_pct"] = example["schema"].take_profit_pct
                params["stop_loss_pct"] = example["schema"].stop_loss_pct
                st.json(params)

            # Load & Run button
            run_key = f"run_{ex_id}"
            result_key = f"result_{ex_id}"

            if st.button(f" Load & Run Live Backtest — {example['schema'].ticker}", key=run_key, type="secondary"):
                with st.spinner(f"Fetching live data and running backtest for {example['schema'].ticker}..."):
                    try:
                        price_data = fetch_stock_data(example["schema"].ticker, period="1y")
                        portfolio = run_backtest(example["schema"], price_data)
                        metrics = compute_metrics(portfolio)
                        st.session_state[result_key] = {
                            "portfolio": portfolio,
                            "price_data": price_data,
                            "metrics": metrics,
                        }
                        st.session_state["schema"] = example["schema"]
                    except Exception as e:
                        st.error(f"Error running backtest: {e}")

            # Results
            if result_key in st.session_state:
                res = st.session_state[result_key]
                metrics = res["metrics"]
                portfolio = res["portfolio"]
                price_data = res["price_data"]

                st.markdown("#####  Results — Here's what the mistake looks like:")
                rc1, rc2, rc3, rc4 = st.columns(4)
                with rc1:
                    metric_card("Total Return (%)", metrics.get("Total Return (%)", 0.0))
                with rc2:
                    metric_card("Win Rate (%)", metrics.get("Win Rate (%)", 0.0))
                with rc3:
                    metric_card("Total Trades", metrics.get("Total Trades", 0))
                with rc4:
                    metric_card("Profit Factor", metrics.get("Profit Factor", "N/A"))

                fig = create_backtest_chart(portfolio, price_data)
                st.plotly_chart(fig, width="stretch")

                st.error(example["lesson"])

                # Suggest exploring further
                st.info(
                    "Want to fix this? This strategy has been loaded as your active strategy. "
                    "Head to the ** Optimizer tab** to find better parameters, "
                    "or try the ** Backtest tab** to experiment with different settings."
                )

            st.markdown("---")