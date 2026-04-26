"""
ui/styles.py
Premium dark theme for Quant Lab — C-suite fintech demo quality.
No emojis. Glassmorphism cards, smooth animations, Inter typography.
"""

DARK_VARS = {
    "--ql-bg":           "#07090f",
    "--ql-bg2":          "#0d1117",
    "--ql-bg3":          "#131c2e",
    "--ql-bg4":          "#1a2540",
    "--ql-border":       "rgba(255,255,255,0.07)",
    "--ql-border-hi":    "rgba(255,255,255,0.14)",
    "--ql-text":         "#eaf0fb",
    "--ql-text2":        "#8899b4",
    "--ql-text3":        "#4a5a73",
    "--ql-accent":       "#3b82f6",
    "--ql-accent-glow":  "rgba(59,130,246,0.18)",
    "--ql-accent2":      "#06b6d4",
    "--ql-positive":     "#10b981",
    "--ql-negative":     "#f43f5e",
    "--ql-warning":      "#f59e0b",
    "--ql-tag-bg":       "#1a2540",
}


def _vars_to_css(d: dict) -> str:
    return "\n  ".join(f"{k}: {v};" for k, v in d.items())


BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Keyframe Animations ─────────────────────────────────────────── */
@keyframes fadeIn {{
  from {{ opacity: 0; transform: translateY(10px); }}
  to   {{ opacity: 1; transform: translateY(0); }}
}}
@keyframes slideInLeft {{
  from {{ opacity: 0; transform: translateX(-16px); }}
  to   {{ opacity: 1; transform: translateX(0); }}
}}
@keyframes shimmer {{
  0%   {{ background-position: -200% center; }}
  100% {{ background-position: 200% center; }}
}}
@keyframes pulseDot {{
  0%, 100% {{ opacity: 1; transform: scale(1); }}
  50%       {{ opacity: 0.5; transform: scale(0.85); }}
}}
@keyframes gradientShift {{
  0%   {{ background-position: 0% 50%; }}
  50%  {{ background-position: 100% 50%; }}
  100% {{ background-position: 0% 50%; }}
}}
@keyframes borderGlow {{
  0%, 100% {{ box-shadow: 0 0 0 0 rgba(59,130,246,0); }}
  50%       {{ box-shadow: 0 0 16px 2px rgba(59,130,246,0.22); }}
}}
@keyframes countUp {{
  from {{ opacity: 0; transform: translateY(8px); }}
  to   {{ opacity: 1; transform: translateY(0); }}
}}

/* ── CSS Variables ────────────────────────────────────────────────── */
:root {{
  {vars}
}}

/* ── Global Reset ─────────────────────────────────────────────────── */
html, body, .stApp {{
  background-color: var(--ql-bg) !important;
  color: var(--ql-text) !important;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
  font-size: 13.5px;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}}

/* Subtle grid texture overlay */
.stApp::before {{
  content: '';
  position: fixed;
  inset: 0;
  background-image:
    linear-gradient(rgba(59,130,246,0.018) 1px, transparent 1px),
    linear-gradient(90deg, rgba(59,130,246,0.018) 1px, transparent 1px);
  background-size: 48px 48px;
  pointer-events: none;
  z-index: 0;
}}

/* ── Typography ───────────────────────────────────────────────────── */
h1 {{
  font-family: 'Inter', sans-serif !important;
  font-size: 1.55rem !important;
  font-weight: 800 !important;
  letter-spacing: -0.03em !important;
  color: var(--ql-text) !important;
  background: linear-gradient(135deg, #eaf0fb 0%, #3b82f6 60%, #06b6d4 100%);
  background-size: 200% auto;
  -webkit-background-clip: text !important;
  -webkit-text-fill-color: transparent !important;
  background-clip: text !important;
  animation: shimmer 4s linear infinite, fadeIn 0.6s ease-out both;
  padding-bottom: 0.3rem !important;
}}

h2 {{
  font-family: 'Inter', sans-serif !important;
  font-size: 0.72rem !important;
  font-weight: 700 !important;
  letter-spacing: 0.12em !important;
  text-transform: uppercase !important;
  color: var(--ql-text2) !important;
  margin-top: 1.6rem !important;
  margin-bottom: 0.8rem !important;
  border-bottom: 1px solid var(--ql-border) !important;
  padding-bottom: 6px !important;
}}

h3 {{
  font-family: 'Inter', sans-serif !important;
  font-size: 1.05rem !important;
  font-weight: 700 !important;
  letter-spacing: -0.01em !important;
  color: var(--ql-text) !important;
}}

h4 {{
  font-family: 'Inter', sans-serif !important;
  font-size: 0.78rem !important;
  font-weight: 600 !important;
  letter-spacing: 0.08em !important;
  text-transform: uppercase !important;
  color: var(--ql-text2) !important;
  margin-bottom: 0.5rem !important;
}}

p, li {{
  color: var(--ql-text) !important;
  line-height: 1.65 !important;
}}

.stCaption, [data-testid="stCaptionContainer"] p {{
  color: var(--ql-text2) !important;
  font-size: 11.5px !important;
  letter-spacing: 0.02em;
}}

code {{
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 11.5px !important;
  background: var(--ql-bg4) !important;
  border: 1px solid var(--ql-border) !important;
  border-radius: 3px !important;
  padding: 1px 5px !important;
  color: var(--ql-accent2) !important;
}}

/* ── Main content ─────────────────────────────────────────────────── */
.main .block-container {{
  padding-top: 1.8rem !important;
  padding-bottom: 3rem !important;
  max-width: 1440px;
  animation: fadeIn 0.5s ease-out both;
}}

/* ── Sidebar ──────────────────────────────────────────────────────── */
section[data-testid="stSidebar"] {{
  background: linear-gradient(180deg, #0a0f1e 0%, #0d1117 100%) !important;
  border-right: 1px solid var(--ql-border) !important;
}}

section[data-testid="stSidebar"] > div {{
  animation: slideInLeft 0.4s ease-out both;
}}

section[data-testid="stSidebar"] .stMarkdown h3 {{
  font-size: 0.65rem !important;
  font-weight: 700 !important;
  letter-spacing: 0.14em !important;
  text-transform: uppercase !important;
  color: var(--ql-accent) !important;
  border-bottom: 1px solid var(--ql-border) !important;
  padding-bottom: 4px !important;
  margin-top: 1.2rem !important;
  margin-bottom: 0.6rem !important;
}}

/* Sidebar metric summary box */
.ql-sidebar-strategy {{
  background: var(--ql-bg3);
  border: 1px solid var(--ql-border-hi);
  border-left: 3px solid var(--ql-accent);
  border-radius: 4px;
  padding: 10px 12px;
  margin-top: 8px;
  animation: fadeIn 0.4s ease-out;
}}

/* ── Tabs ─────────────────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {{
  background: transparent !important;
  border-bottom: 1px solid var(--ql-border) !important;
  gap: 0 !important;
  padding: 0 !important;
}}

.stTabs [data-baseweb="tab"] {{
  background: transparent !important;
  color: var(--ql-text3) !important;
  font-family: 'Inter', sans-serif !important;
  font-size: 11px !important;
  font-weight: 600 !important;
  letter-spacing: 0.1em !important;
  text-transform: uppercase !important;
  padding: 12px 20px !important;
  border: none !important;
  border-bottom: 2px solid transparent !important;
  border-radius: 0 !important;
  transition: color 0.2s ease, background 0.2s ease;
}}

.stTabs [data-baseweb="tab"]:hover {{
  color: var(--ql-text) !important;
  background: rgba(59,130,246,0.05) !important;
}}

.stTabs [aria-selected="true"] {{
  color: var(--ql-accent) !important;
  border-bottom: 2px solid var(--ql-accent) !important;
  background: transparent !important;
}}

[data-baseweb="tab-highlight"] {{ display: none !important; }}

/* Tab content animation */
[data-testid="stTabsTabPanel"] {{
  animation: fadeIn 0.35s ease-out both;
}}

/* ── Buttons ──────────────────────────────────────────────────────── */
.stButton > button {{
  font-family: 'Inter', sans-serif !important;
  font-size: 11px !important;
  font-weight: 700 !important;
  letter-spacing: 0.09em !important;
  text-transform: uppercase !important;
  border-radius: 4px !important;
  padding: 9px 20px !important;
  transition: all 0.2s ease !important;
  position: relative;
  overflow: hidden;
}}

.stButton > button::after {{
  content: '';
  position: absolute;
  inset: 0;
  background: rgba(255,255,255,0.06);
  opacity: 0;
  transition: opacity 0.2s;
}}

.stButton > button:hover::after {{ opacity: 1; }}

.stButton > button[kind="primary"],
.stButton > button[data-testid="baseButton-primary"] {{
  background: linear-gradient(135deg, #2563eb 0%, #3b82f6 100%) !important;
  color: #ffffff !important;
  border: 1px solid rgba(59,130,246,0.5) !important;
  box-shadow: 0 4px 15px rgba(59,130,246,0.25) !important;
}}

.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="baseButton-primary"]:hover {{
  box-shadow: 0 6px 20px rgba(59,130,246,0.4) !important;
  transform: translateY(-1px) !important;
}}

.stButton > button[kind="secondary"],
.stButton > button[data-testid="baseButton-secondary"] {{
  background: transparent !important;
  color: var(--ql-text2) !important;
  border: 1px solid var(--ql-border-hi) !important;
}}

.stButton > button[kind="secondary"]:hover {{
  color: var(--ql-text) !important;
  border-color: var(--ql-accent) !important;
  background: var(--ql-accent-glow) !important;
}}

/* ── Inputs ───────────────────────────────────────────────────────── */
.stTextInput input, .stNumberInput input, .stTextArea textarea {{
  background: var(--ql-bg3) !important;
  border: 1px solid var(--ql-border) !important;
  border-radius: 4px !important;
  color: var(--ql-text) !important;
  font-family: 'Inter', sans-serif !important;
  font-size: 13px !important;
  transition: border-color 0.2s, box-shadow 0.2s !important;
}}

.stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {{
  border-color: var(--ql-accent) !important;
  box-shadow: 0 0 0 3px var(--ql-accent-glow) !important;
  outline: none !important;
}}

[data-testid="stSelectbox"] > div > div {{
  background: var(--ql-bg3) !important;
  border: 1px solid var(--ql-border) !important;
  border-radius: 4px !important;
  color: var(--ql-text) !important;
  transition: border-color 0.2s !important;
}}

[data-testid="stSelectbox"] > div > div:focus-within {{
  border-color: var(--ql-accent) !important;
  box-shadow: 0 0 0 3px var(--ql-accent-glow) !important;
}}

/* Widget labels */
[data-testid="stWidgetLabel"] p,
.stSlider label p, .stRadio label p,
.stSelectbox label p, .stTextInput label p,
.stNumberInput label p, .stTextArea label p,
.stMultiSelect label p {{
  font-size: 10.5px !important;
  font-weight: 700 !important;
  letter-spacing: 0.09em !important;
  text-transform: uppercase !important;
  color: var(--ql-text2) !important;
}}

/* Slider */
.stSlider [data-testid="stSlider"] div[role="slider"] {{
  background: var(--ql-accent) !important;
  box-shadow: 0 0 8px var(--ql-accent-glow) !important;
}}

/* Radio */
.stRadio [role="radiogroup"] label span {{
  color: var(--ql-text) !important;
  text-transform: none !important;
  font-size: 13px !important;
  letter-spacing: 0 !important;
  font-weight: 400 !important;
}}

/* ── Metric Cards ─────────────────────────────────────────────────── */
[data-testid="stMetric"] {{
  background: var(--ql-bg2) !important;
  border: 1px solid var(--ql-border) !important;
  border-top: 2px solid var(--ql-accent) !important;
  border-radius: 6px !important;
  padding: 16px 18px !important;
  transition: border-color 0.2s, transform 0.2s, box-shadow 0.2s !important;
  animation: fadeIn 0.4s ease-out both;
}}

[data-testid="stMetric"]:hover {{
  border-color: rgba(255,255,255,0.12) !important;
  border-top-color: var(--ql-accent2) !important;
  transform: translateY(-2px) !important;
  box-shadow: 0 8px 30px rgba(0,0,0,0.3) !important;
}}

[data-testid="stMetricLabel"] p {{
  font-size: 9.5px !important;
  font-weight: 700 !important;
  letter-spacing: 0.12em !important;
  text-transform: uppercase !important;
  color: var(--ql-text2) !important;
}}

[data-testid="stMetricValue"] {{
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 1.5rem !important;
  font-weight: 500 !important;
  color: var(--ql-text) !important;
  animation: countUp 0.5s ease-out both;
}}

/* ── Expanders ────────────────────────────────────────────────────── */
.stExpander {{
  border: 1px solid var(--ql-border) !important;
  border-radius: 6px !important;
  background: var(--ql-bg2) !important;
  margin-bottom: 8px !important;
  transition: border-color 0.2s;
}}

.stExpander:hover {{
  border-color: var(--ql-border-hi) !important;
}}

.stExpander summary {{
  font-family: 'Inter', sans-serif !important;
  font-size: 11px !important;
  font-weight: 700 !important;
  letter-spacing: 0.08em !important;
  text-transform: uppercase !important;
  color: var(--ql-text2) !important;
  padding: 12px 14px !important;
  transition: color 0.2s;
}}

.stExpander summary:hover {{
  color: var(--ql-text) !important;
}}

/* ── Bordered Containers ──────────────────────────────────────────── */
[data-testid="stVerticalBlockBorderWrapper"] {{
  border: 1px solid var(--ql-border) !important;
  border-radius: 8px !important;
  background: var(--ql-bg2) !important;
  padding: 20px !important;
  transition: border-color 0.2s, box-shadow 0.2s;
  animation: fadeIn 0.4s ease-out both;
}}

[data-testid="stVerticalBlockBorderWrapper"]:hover {{
  border-color: var(--ql-border-hi) !important;
  box-shadow: 0 4px 24px rgba(0,0,0,0.25) !important;
}}

/* ── Alert Banners ────────────────────────────────────────────────── */
[data-testid="stInfo"] {{
  background: rgba(59,130,246,0.07) !important;
  border: 1px solid rgba(59,130,246,0.2) !important;
  border-left: 3px solid var(--ql-accent) !important;
  border-radius: 4px !important;
  animation: fadeIn 0.3s ease-out;
}}

[data-testid="stSuccess"] {{
  background: rgba(16,185,129,0.07) !important;
  border: 1px solid rgba(16,185,129,0.2) !important;
  border-left: 3px solid var(--ql-positive) !important;
  border-radius: 4px !important;
  animation: fadeIn 0.3s ease-out;
}}

[data-testid="stWarning"] {{
  background: rgba(245,158,11,0.07) !important;
  border: 1px solid rgba(245,158,11,0.2) !important;
  border-left: 3px solid var(--ql-warning) !important;
  border-radius: 4px !important;
  animation: fadeIn 0.3s ease-out;
}}

[data-testid="stError"] {{
  background: rgba(244,63,94,0.07) !important;
  border: 1px solid rgba(244,63,94,0.2) !important;
  border-left: 3px solid var(--ql-negative) !important;
  border-radius: 4px !important;
  animation: fadeIn 0.3s ease-out;
}}

/* ── Dataframes ───────────────────────────────────────────────────── */
[data-testid="stDataFrame"] {{
  border: 1px solid var(--ql-border) !important;
  border-radius: 6px !important;
  animation: fadeIn 0.4s ease-out both;
}}

/* ── Plotly Charts ────────────────────────────────────────────────── */
[data-testid="stPlotlyChart"] {{
  border: 1px solid var(--ql-border) !important;
  border-radius: 8px !important;
  background: var(--ql-bg2) !important;
  overflow: hidden;
  animation: fadeIn 0.5s ease-out both;
}}

/* ── Dividers ─────────────────────────────────────────────────────── */
hr {{
  border: none !important;
  border-top: 1px solid var(--ql-border) !important;
  margin: 18px 0 !important;
}}

/* ── Spinner ──────────────────────────────────────────────────────── */
[data-testid="stSpinner"] {{ color: var(--ql-accent) !important; }}

/* ── Progress bar ─────────────────────────────────────────────────── */
[data-testid="stProgressBar"] > div {{
  background: var(--ql-bg4) !important;
  border-radius: 2px !important;
  height: 3px !important;
}}
[data-testid="stProgressBar"] > div > div {{
  background: linear-gradient(90deg, var(--ql-accent), var(--ql-accent2)) !important;
  border-radius: 2px !important;
}}

/* ── Tags / Multiselect ───────────────────────────────────────────── */
[data-baseweb="tag"] {{
  background: var(--ql-bg4) !important;
  border: 1px solid var(--ql-border-hi) !important;
  border-radius: 3px !important;
}}

/* ── JSON Viewer ──────────────────────────────────────────────────── */
[data-testid="stJson"] {{
  background: var(--ql-bg3) !important;
  border: 1px solid var(--ql-border) !important;
  border-radius: 4px !important;
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 12px !important;
}}

/* ── Tooltip ──────────────────────────────────────────────────────── */
[data-testid="stTooltipHoverTarget"] {{ color: var(--ql-text3) !important; }}

/* ── Custom HTML Components ───────────────────────────────────────── */

/* Section header */
.ql-section {{
  font-family: 'Inter', sans-serif;
  font-size: 9.5px;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--ql-text2);
  border-bottom: 1px solid var(--ql-border);
  padding-bottom: 5px;
  margin: 24px 0 16px 0;
}}

/* Status badge */
.ql-badge {{
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-family: 'Inter', sans-serif;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  padding: 3px 8px;
  border-radius: 3px;
}}
.ql-badge-pass  {{ background: rgba(16,185,129,0.12); color: #10b981; border: 1px solid rgba(16,185,129,0.25); }}
.ql-badge-warn  {{ background: rgba(245,158,11,0.12); color: #f59e0b; border: 1px solid rgba(245,158,11,0.25); }}
.ql-badge-fail  {{ background: rgba(244,63,94,0.12);  color: #f43f5e; border: 1px solid rgba(244,63,94,0.25); }}
.ql-badge-info  {{ background: rgba(59,130,246,0.12); color: #3b82f6; border: 1px solid rgba(59,130,246,0.25); }}

/* Live dot */
.ql-live-dot {{
  display: inline-block;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--ql-positive);
  animation: pulseDot 1.8s ease-in-out infinite;
}}

/* Gradient card */
.ql-hero-card {{
  background: linear-gradient(135deg, rgba(59,130,246,0.1) 0%, rgba(6,182,212,0.06) 100%);
  border: 1px solid rgba(59,130,246,0.2);
  border-radius: 10px;
  padding: 24px 28px;
  margin-bottom: 20px;
  position: relative;
  overflow: hidden;
  animation: fadeIn 0.6s ease-out both;
}}
.ql-hero-card::before {{
  content: '';
  position: absolute;
  top: -50%;
  right: -20%;
  width: 300px;
  height: 300px;
  background: radial-gradient(circle, rgba(59,130,246,0.08) 0%, transparent 70%);
  pointer-events: none;
}}

/* KPI stat row */
.ql-kpi {{
  font-family: 'JetBrains Mono', monospace;
  font-size: 1.75rem;
  font-weight: 500;
  color: var(--ql-text);
  letter-spacing: -0.02em;
  animation: countUp 0.6s ease-out both;
}}
.ql-kpi-label {{
  font-family: 'Inter', sans-serif;
  font-size: 9.5px;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--ql-text2);
  margin-top: 2px;
}}

/* Grade display */
.ql-grade {{
  font-family: 'Inter', sans-serif;
  font-size: 2.6rem;
  font-weight: 800;
  letter-spacing: -0.04em;
  line-height: 1;
  animation: countUp 0.5s ease-out both;
}}

/* Segmented control override */
[data-testid="stSegmentedControl"] {{
  background: var(--ql-bg3) !important;
  border: 1px solid var(--ql-border) !important;
  border-radius: 6px !important;
  padding: 3px !important;
}}
"""


def get_css(dark_mode: bool = True) -> str:
    vars_str = _vars_to_css(DARK_VARS)
    css = BASE_CSS.format(vars=vars_str)
    return f"<style>\n{css}\n</style>"


def inject_css(dark_mode: bool = True):
    import streamlit as st
    st.markdown(get_css(dark_mode), unsafe_allow_html=True)
