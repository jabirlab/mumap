"""
MUMAP — Mumbai Urban Microbiome Atlas Project
Streamlit Interactive Analytics Dashboard
Science Honors Program · Jabir Hussain · KC College
"""

import os
import subprocess
import base64
import json
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# ═══════════════════════════════════════════════════════════════
# PAGE CONFIG
# ═══════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="MUMAP — Mumbai Urban Microbiome Atlas Project",
    page_icon="🦠",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={"About": "MUMAP · BSc Microbiology SHP · Jabir Hussain, KC College Mumbai"},
)

# ═══════════════════════════════════════════════════════════════
# GLOBAL CONSTANTS
# ═══════════════════════════════════════════════════════════════
ABX_LIST = ["AMP", "CIP", "TET", "GEN", "CHL", "CTX", "SXT", "MEM"]
ABX_NAMES = {
    "AMP": "Ampicillin",        "CIP": "Ciprofloxacin",
    "TET": "Tetracycline",      "GEN": "Gentamicin",
    "CHL": "Chloramphenicol",   "CTX": "Cefotaxime",
    "SXT": "Trimethoprim-Sulfa","MEM": "Meropenem",
}
SITE_COLORS = {
    "MHM-1": "#ff4d6d", "MHM-2": "#ff6b8b", "MHM-3": "#ff8fa3",
    "NHR-1": "#d90429", "NHR-2": "#ef233c",
    "GRG-1": "#00ff9d", "GRG-2": "#3bf7a8",
}
DARK = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(10,15,30,0)",
    plot_bgcolor="rgba(15,23,42,0.6)",
    font=dict(family="'Inter','Segoe UI',sans-serif", color="#e2e8f0", size=12),
    margin=dict(l=40, r=40, t=60, b=40),
    autosize=True,
)
PLOTLY_CONFIG = dict(responsive=True, displayModeBar=False)
PAGES = [
    "🏠 Home", "🗺️ Map Atlas", "📊 Resistance",
    "📈 Dose-Response", "💻 In Silico", "📥 Contribute", "ℹ️ About",
]

# Mapping clean URL values back to exact state variables
URL_MAP = {p.split()[-1].lower(): p for p in PAGES}
URL_MAP["map"] = "🗺️ Map Atlas"

# ═══════════════════════════════════════════════════════════════
# ROUTING & SESSION STATE
# ═══════════════════════════════════════════════════════════════
# Read active page from query string params or session state fallback
query_param_page = st.query_params.get("nav", "")
if query_param_page in URL_MAP:
    st.session_state.page = URL_MAP[query_param_page]
elif "page" not in st.session_state:
    st.session_state.page = "🏠 Home"

if "pr_url" not in st.session_state:
    st.session_state.pr_url = None
if "git_logs" not in st.session_state:
    st.session_state.git_logs = []

# ═══════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════
@st.cache_data
def load_json(path):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None

def img_to_b64(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""

def nav_to(page):
    st.session_state.page = page
    # Set standard clean URL token string format, e.g. "?nav=resistance"
    st.query_params["nav"] = page.split()[-1].lower()
    st.rerun()

def color_significant(val):
    if val == "✓ YES": return "color: #00ff9d; font-weight: bold"
    if val == "✗ NO":  return "color: #ff4d6d"
    return ""

# ═══════════════════════════════════════════════════════════════
# DATA
# ═══════════════════════════════════════════════════════════════
amr_results   = load_json("webapp/data/amr_results.json")
curves_data   = load_json("webapp/data/curves.json")
insilico_data = load_json("webapp/data/insilico.json")

site_names: dict = {}
if amr_results:
    site_names = {s: amr_results["site_stats"][s]["site_name"] for s in amr_results["sites"]}

LOGO_B64 = img_to_b64("webapp/assets/logo.png")
logo_src = f"data:image/png;base64,{LOGO_B64}" if LOGO_B64 else ""

# ═══════════════════════════════════════════════════════════════
# CSS
# ═══════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* Prevent horizontal scroll globally */
html, body {
    max-width: 100vw;
    overflow-x: hidden !important;
}
[data-testid="stAppViewContainer"],
[data-testid="stAppViewContainer"] > .main,
.block-container {
    max-width: 100% !important;
    overflow-x: hidden !important;
}
*, *:before, *:after {
    box-sizing: border-box !important;
}

#MainMenu, footer, [data-testid="stSidebar"],
[data-testid="collapsedControl"] { display: none !important; }
header[data-testid="stHeader"] { display: none !important; }

/* By default, hide the mobile nav panel on widescreen desktops */
div[data-testid="stElementContainer"]:has(.mobile-nav-panel) {
    display: none !important;
}

@media (max-width: 768px) {
    /* Hide the overflowing desktop link cluster */
    .nav-links {
        display: none !important;
    }
    /* Show the mobile nav panel on mobile */
    div[data-testid="stElementContainer"]:has(.mobile-nav-panel) {
        display: block !important;
    }
    /* Stacking columns on mobile device viewports */
    div[data-testid="column"],
    div[data-testid="stColumn"] {
        min-width: 100% !important;
        margin-left: 0 !important;
        margin-right: 0 !important;
    }
}

:root {
    --app-gutter: 2.5rem;
}

html, body, [data-testid="stAppViewContainer"] {
    background: #070d1a !important; color: #e2e8f0;
    font-family: 'Inter', sans-serif;
}
[data-testid="stAppViewContainer"] > .main { background: #070d1a; padding-top: 0 !important; }
.block-container { padding: 0 !important; max-width: 100% !important; }

/* ── Mobile navigation toggle menu ── */
.mobile-nav-panel {
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 0.85rem 1rem 0.75rem;
    background: #111827;
    border-bottom: 1px solid #1e2d4a;
    margin-bottom: 0.5rem;
}
.mobile-nav-toggle {
    border: none;
    outline: none;
    width: 100%;
    max-width: 360px;
    margin: 0 auto;
}
.mobile-nav-toggle summary {
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    width: 100%;
    max-width: 360px;
    min-height: 54px;
    margin: 0 auto;
    padding: 0.7rem 1rem;
    background: rgba(15, 23, 42, 0.8);
    border: 1px solid #1e2d4a;
    border-radius: 10px;
    color: #e2e8f0;
    font-size: 0.95rem;
    font-weight: 600;
    cursor: pointer;
    list-style: none;
    transition: all 0.2s ease;
    user-select: none;
}
.mobile-nav-toggle summary::-webkit-details-marker { display: none; }
.mobile-nav-toggle summary::after {
    content: '▼';
    font-size: 0.7rem;
    color: #64748b;
    transition: transform 0.25s ease;
}
.mobile-nav-toggle[open] summary::after {
    transform: rotate(180deg);
    color: #00d4ff;
}
.mobile-nav-toggle summary::after {
    position: absolute;
    right: 1rem;
    top: 50%;
    transform: translateY(-50%);
}
.mobile-nav-toggle[open] summary::after {
    transform: translateY(-50%) rotate(180deg);
}
.mobile-nav-toggle summary:hover {
    background: rgba(15, 23, 42, 1);
    border-color: rgba(0, 212, 255, 0.3);
}
.mobile-nav-menu {
    display: flex;
    flex-direction: column;
    gap: 2px;
    width: 100%;
    max-width: 360px;
    margin-top: 0.5rem;
    margin-left: auto;
    margin-right: auto;
    padding: 0.4rem;
    background: rgba(15, 23, 42, 0.6);
    border-radius: 10px;
    border: 1px solid #1a2840;
}
.mobile-nav-item {
    display: block;
    padding: 0.65rem 1rem;
    border-radius: 8px;
    color: #94a3b8;
    text-decoration: none !important;
    font-size: 0.88rem;
    font-weight: 500;
    transition: all 0.2s ease;
}
.mobile-nav-item:hover {
    background: rgba(255, 255, 255, 0.04);
    color: #ffffff;
    text-decoration: none !important;
}
.mobile-nav-item.active {
    background: rgba(0, 212, 255, 0.12);
    color: #00d4ff;
    font-weight: 600;
}

/* Nav */
.mumap-nav {
    position: sticky; top: 0; z-index: 9999;
    background: rgba(7,13,26,0.97); backdrop-filter: blur(20px);
    border-bottom: 1px solid #111827;
    display: flex; align-items: center;
    padding: 0 1.5rem; height: 60px; gap: 0;
    box-shadow: 0 2px 20px rgba(0,0,0,0.5);
}
.nav-logo { display:flex; align-items:center; gap:10px; margin-right:1.5rem; flex-shrink:0; }
.nav-logo img { height:34px; width:auto; }
.nav-brand {
    font-size:1.05rem; font-weight:800; letter-spacing:2.5px;
    background:linear-gradient(90deg,#2db88a,#00d4ff);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;
}
.nav-links { display:flex; gap:0.15rem; flex:1; }
.nav-link {
    padding:0.4rem 0.85rem; border-radius:7px; font-size:0.81rem; font-weight:500;
    color:#94a3b8; cursor:pointer; border:none !important; background:transparent;
    transition:all 0.2s ease; white-space:nowrap; text-decoration:none !important;
    outline: none !important; box-shadow: none !important;
}
.nav-link:hover { color:#ffffff; background:rgba(255,255,255,0.04); text-decoration:none !important; }
.nav-link.active { color:#00d4ff; background:rgba(0,212,255,0.1); font-weight:600; text-decoration:none !important; }

/* Streamlit widget overrides */
div[data-testid="metric-container"] {
    background:#0d1627; border:1px solid #1a2840; border-radius:12px;
    padding:1rem 1.25rem; box-shadow:0 4px 20px rgba(0,0,0,0.3);
}
div[data-testid="metric-container"] label {
    color:#64748b !important; font-size:0.72rem !important;
    text-transform:uppercase; letter-spacing:0.07em;
}
div[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color:#00d4ff !important; font-size:1.75rem !important; font-weight:800 !important;
}
div[data-testid="stDataFrameContainer"] {
    border:1px solid #1a2840; border-radius:10px; overflow:hidden;
}
[data-testid="stExpander"] {
    border:1px solid #1a2840 !important; border-radius:10px !important;
    background:rgba(13,22,39,0.5);
}
div.stButton > button {
    background:linear-gradient(135deg,#00d4ff,#0099bb);
    color:#070d1a; border:none; border-radius:8px; font-weight:700;
    padding:0.55rem 1.4rem; box-shadow:0 0 14px rgba(0,212,255,0.3);
    transition:all 0.25s ease;
}
div.stButton > button:hover { transform:translateY(-2px); box-shadow:0 0 22px rgba(0,212,255,0.5); }
div.stDownloadButton > button {
    background:linear-gradient(135deg,#2db88a,#00c97a);
    color:#070d1a; border:none; border-radius:8px; font-weight:700;
    box-shadow:0 0 12px rgba(45,184,138,0.25); transition:all 0.25s ease;
}
div.stDownloadButton > button:hover { transform:translateY(-2px); }
div[data-testid="stTabs"] [data-baseweb="tab-list"] { border-bottom:1px solid #1a2840; }
div[data-testid="stTabs"] [data-baseweb="tab"] { color:#475569; font-weight:500; font-size:0.84rem; }
div[data-testid="stTabs"] [aria-selected="true"] {
    color:#00d4ff !important; border-bottom:2px solid #00d4ff;
    background:rgba(0,212,255,0.06) !important;
}
hr { border-color:#111827 !important; }
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    background:#0f172a; border:1px solid #1a2840; color:#e2e8f0; border-radius:6px;
}
[data-testid="stNumberInput"] input { background:#0f172a; border-color:#1a2840; color:#e2e8f0; }
[data-testid="stMultiSelect"] [data-baseweb="tag"] {
    background:rgba(0,212,255,0.12) !important;
    border-color:rgba(0,212,255,0.25) !important; color:#00d4ff !important;
}

/* Section head */
.section-head { padding: 1.5rem var(--app-gutter) 0.5rem; }
.section-head h2 { font-size: 1.4rem; font-weight: 800; color: #e2e8f0; margin: 0 0 0.25rem; }
.section-head p  { font-size: 0.84rem; color: #475569; margin: 0; line-height: 1.5; }
.explore-head { padding: 1.4rem var(--app-gutter) 0.4rem; }

/* Responsive classes */
.page-content-wrapper,
[class*="st-key-page_body_"] {
    padding: 0.25rem var(--app-gutter) 2rem !important;
}
.home-hero {
    padding: 3.8rem var(--app-gutter) 2.5rem;
}
.home-kpi-grid {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 0.75rem;
    padding: 1.2rem var(--app-gutter);
}
.site-detail-panel {
    margin: 1.2rem var(--app-gutter) 0;
    padding: 1.6rem 2rem;
}
.site-detail-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.75rem;
}
.site-footer {
    margin: 3rem var(--app-gutter) 0;
}

@media (max-width: 992px) {
    .home-kpi-grid {
        grid-template-columns: repeat(3, 1fr);
        padding: 1rem 1.5rem;
    }
}

@media (max-width: 768px) {
    :root {
        --app-gutter: 1rem;
    }
    .page-content-wrapper,
    [class*="st-key-page_body_"] {
        padding: 0.25rem var(--app-gutter) 1.5rem !important;
    }
    .home-hero {
        padding: 2.5rem var(--app-gutter) 1.5rem !important;
    }
    .home-kpi-grid {
        grid-template-columns: repeat(2, 1fr);
        padding: 0.8rem var(--app-gutter) !important;
    }
    .site-detail-panel {
        margin: 1rem var(--app-gutter) 0 !important;
        padding: 1.2rem 1.2rem !important;
    }
    .site-footer {
        margin: 2rem var(--app-gutter) 0 !important;
    }
    .section-head,
    .explore-head {
        padding: 1rem var(--app-gutter) 0.4rem !important;
    }
    .mumap-nav {
        padding: 0 1rem !important;
    }
}

@media (max-width: 480px) {
    .home-kpi-grid {
        grid-template-columns: 1fr;
    }
    .site-detail-grid {
        grid-template-columns: 1fr;
    }
}

/* Responsive Plotly & Folium map containers */
[data-testid="stPlotlyChart"] {
    padding: 0 0.25rem;
}
[data-testid="stPlotlyChart"] > div {
    border-radius: 12px;
    overflow: hidden;
}
[data-testid="stCustomComponentV1"] iframe,
iframe[title*="streamlit_folium"] {
    border-radius: 12px !important;
    border: 1px solid #1a2840 !important;
    background: #0a0f1e !important;
    width: 100% !important;
    display: block !important;
}

/* Responsive metric cards on mobile */
@media (max-width: 768px) {
    [data-testid="stPlotlyChart"] {
        padding: 0 0.25rem;
    }
    div[data-testid="metric-container"] {
        padding: 0.6rem 0.8rem !important;
    }
    div[data-testid="metric-container"] [data-testid="stMetricValue"] {
        font-size: 1.3rem !important;
    }
    /* Prevent text overflow in expanders */
    [data-testid="stExpander"] {
        overflow-x: hidden !important;
    }
    [data-testid="stExpander"] p, [data-testid="stExpander"] span {
        word-break: break-word !important;
        overflow-wrap: break-word !important;
    }
}
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# NAVBAR (REFACTORED NAVIGATION WITH NATIVE LINK ROUTING)
# ═══════════════════════════════════════════════════════════════
logo_img_html = (f'<img src="{logo_src}" alt="MUMAP Logo">' if logo_src
                 else '<span style="font-size:1.4rem">🦠</span>')

# Generate standard HTML target parameters links so they operate directly natively inside parent window framework frame
nav_links_html = "".join(
    f'<a href="?nav={p.split()[-1].lower()}" target="_self" class="nav-link {"active" if st.session_state.page == p else ""}">{p}</a>'
    for p in PAGES
)

# 2. GENERATE DESKTOP HEADER MARKDOWN (HIDDEN ON MOBILE VIA CSS MEDIA QUERIES)
# Add an intentional wrapper class '.desktop-only-nav' to separate the views
st.markdown(f"""
<div class="mumap-nav desktop-only-nav">
  <a href="?nav=home" target="_self" class="nav-logo" style="text-decoration:none; cursor:pointer; color:inherit;">{logo_img_html}<span class="nav-brand" style="cursor:pointer;">MUMAP</span></a>
  <div class="nav-links">{nav_links_html}</div>
</div>
""", unsafe_allow_html=True)

# 3. GENERATE MOBILE COLLAPSIBLE DROPDOWN (ONLY SHOWS ON MOBILE VIEWS)
# Custom HTML details/summary menu — avoids BaseWeb selectbox auto-scroll bug
_cur = st.session_state.page
_nav_items = "".join(
    f'<a href="?nav={p.split()[-1].lower()}" target="_self" '
    f'class="mobile-nav-item {"active" if _cur == p else ""}">{p}</a>'
    for p in PAGES
)
st.markdown(f'''
<div class="mobile-nav-panel">
  <details class="mobile-nav-toggle">
    <summary>{_cur}</summary>
    <nav class="mobile-nav-menu">
      {_nav_items}
    </nav>
  </details>
</div>
''', unsafe_allow_html=True)

current_page = st.session_state.page

# ═══════════════════════════════════════════════════════════════
# RENDER_FILTERS — must be defined before routing block
# ═══════════════════════════════════════════════════════════════
def render_filters(show_abx=True):
    if not amr_results:
        st.error("No data available. Run `pipeline/main.py` first.")
        return [], [], [], (0.0, 1.0), [], {}

    all_sites  = amr_results["sites"]
    all_genera = sorted({iso["genus"] for iso in amr_results["isolates"]})

    with st.expander("🔧 Filters", expanded=True):
        fc1, fc2, fc3, fc4 = st.columns([2, 2, 2, 1])
        with fc1:
            sel_sites = st.multiselect("Sampling Sites", all_sites, default=all_sites,
                                       format_func=lambda x: f"{x} · {site_names.get(x,x)}")
        with fc2:
            sel_genera = st.multiselect("Bacterial Genera", all_genera, default=all_genera)
        with fc3:
            if show_abx:
                sel_abx = st.multiselect("Antibiotics", ABX_LIST, default=ABX_LIST,
                                         format_func=lambda x: f"{x} — {ABX_NAMES[x]}")
            else:
                sel_abx = list(ABX_LIST)
        with fc4:
            mar_range = st.slider("MAR Range", 0.0, 1.0, (0.0, 1.0), 0.05)

    filtered = [
        iso for iso in amr_results["isolates"]
        if iso["site"] in sel_sites
        and iso["genus"] in sel_genera
        and mar_range[0] <= iso["mar_index"] <= mar_range[1]
    ]
    scm = {site_names.get(k, k): v for k, v in SITE_COLORS.items()}

    ic = st.columns(4)
    ic[0].caption(f"**{len(filtered)}** isolates")
    ic[1].caption(f"**{len(sel_sites)}** sites")
    ic[2].caption(f"**{len(sel_genera)}** genera")
    if filtered:
        rows = []
        for iso in filtered:
            row = {"id": iso["id"], "site": iso["site"],
                   "genus": iso["genus"], "mar": iso["mar_index"]}
            for a in ABX_LIST:
                row[a] = iso["sir"][a]
            rows.append(row)
        with ic[3]:
            st.download_button("⬇ CSV", pd.DataFrame(rows).to_csv(index=False),
                               "MUMAP_Filtered.csv", "text/csv", use_container_width=True)
    return sel_sites, sel_abx, sel_genera, mar_range, filtered, scm


# ═══════════════════════════════════════════════════════════════════════════════
# ██████████████████████████  PAGE: HOME  ████████████████████████████████████
# ═══════════════════════════════════════════════════════════════════════════════
if current_page == "🏠 Home":

    # ── Hero ──────────────────────────────────────────────────────────────────
    logo_img = (
        f'<img src="{logo_src}" alt="MUMAP" style="height:115px;width:auto;'
        'filter:drop-shadow(0 4px 28px rgba(45,184,138,0.4));margin-bottom:1.4rem;">'
        if logo_src else '<div style="font-size:5rem;margin-bottom:1.2rem;">🦠</div>'
    )
    st.markdown(f"""
<div class="home-hero" style="background:radial-gradient(ellipse 110% 65% at 50% 0%,
            rgba(45,184,138,0.07) 0%,rgba(0,212,255,0.04) 40%,transparent 68%),#070d1a;
            text-align:center;">
  {logo_img}
  <h1 style="margin:0; font-size:clamp(2rem,5vw,3.4rem); font-weight:900;
             letter-spacing:-0.02em; color:#e2e8f0; line-height:1.15;">
    Mumbai Urban Microbiome Atlas Project
  </h1>
  <p style="margin:0.75rem 0 0.35rem; color:#64748b; font-size:1rem;">
    Antimicrobial Resistance Surveillance Platform
  </p>
  <p style="margin:0 0 1.8rem; font-size:0.78rem; color:#334155;">
    Science Honors Program &nbsp;·&nbsp;
    <strong style="color:#475569;">Jabir Hussain</strong> &nbsp;·&nbsp;
    BSc Microbiology &nbsp;·&nbsp; KC College, Churchgate &nbsp;·&nbsp; HSNC University
  </p>
  <div style="display:flex;gap:0.5rem;flex-wrap:wrap;justify-content:center;">
    <span style="background:rgba(45,184,138,0.12);border:1px solid rgba(45,184,138,0.3);
                 color:#2db88a;padding:0.28rem 0.85rem;border-radius:20px;
                 font-size:0.76rem;font-weight:600;">🗺️ 7 Sampling Sites</span>
    <span style="background:rgba(0,212,255,0.10);border:1px solid rgba(0,212,255,0.25);
                 color:#00d4ff;padding:0.28rem 0.85rem;border-radius:20px;
                 font-size:0.76rem;font-weight:600;">🧫 140 Isolates</span>
    <span style="background:rgba(255,255,255,0.04);border:1px solid #1a2840;
                 color:#94a3b8;padding:0.28rem 0.85rem;border-radius:20px;
                 font-size:0.76rem;font-weight:600;">💊 8 Antibiotics</span>
    <span style="background:rgba(167,139,250,0.10);border:1px solid rgba(167,139,250,0.25);
                 color:#a78bfa;padding:0.28rem 0.85rem;border-radius:20px;
                 font-size:0.76rem;font-weight:600;">📊 Open Source</span>
  </div>
</div>
<hr style="border-color:#111827;margin:0;">
""", unsafe_allow_html=True)

    # ── KPI strip ─────────────────────────────────────────────────────────────
    if amr_results:
        all_iso  = amr_results["isolates"]
        all_mars = [i["mar_index"] for i in all_iso]
        mean_mar = np.mean(all_mars)
        n_mdr    = sum(1 for m in all_mars if m >= 0.5)
        n_s      = len(amr_results["sites"])
        kw_p     = amr_results.get("statistics", {}).get("kruskal_wallis", {}).get("p")
        mdr_pct  = int(100 * n_mdr / len(all_iso))
        mc       = "#ff4d6d" if mean_mar >= 0.4 else ("#ffb347" if mean_mar >= 0.2 else "#2db88a")

        def _kc(label, value, sub, color="#00d4ff"):
            return (
                f'<div style="background:#0d1627;border:1px solid #1a2840;border-radius:12px;padding:1rem 1.1rem;">'
                f'<div style="font-size:0.68rem;text-transform:uppercase;letter-spacing:0.09em;'
                f'color:#64748b;font-weight:600;margin-bottom:0.4rem;">{label}</div>'
                f'<div style="font-size:1.85rem;font-weight:800;color:{color};">{value}</div>'
                f'<div style="font-size:0.68rem;color:#334155;margin-top:0.2rem;">{sub}</div>'
                f'</div>'
            )

        st.markdown(f"""
<div class="home-kpi-grid" style="background:#070d1a;">
  {_kc("Total Isolates", len(all_iso), f"Across {n_s} sites")}
  {_kc("Sampling Sites", n_s, "Creek · Hospital · Beach", "#2db88a")}
  {_kc("Mean MAR Index", f"{mean_mar:.3f}", "Threshold: 0.2", mc)}
  {_kc("MDR Isolates ≥ 0.5", n_mdr, f"{mdr_pct}% of dataset", "#ff4d6d")}
  {_kc("K-W p-value", f"{kw_p:.1e}" if kw_p else "—",
       "Significant ✓" if kw_p and kw_p < 0.05 else "Not significant", "#a78bfa")}
</div>
<hr style="border-color:#111827;margin:0;">
""", unsafe_allow_html=True)

        # ── Site Explorer ──────────────────────────────────────────────────────
        st.markdown("""
<div class="explore-head">
  <h2 style="font-size:1.15rem;font-weight:700;color:#e2e8f0;margin:0 0 0.2rem;">
    🔍 Explore Sampling Sites
  </h2>
  <p style="color:#475569;font-size:0.82rem;margin:0;">
    Search by site name or click a card below to view full AMR profile
  </p>
</div>
""", unsafe_allow_html=True)

        with st.container(key="page_body_home_explorer"):
            all_sites = amr_results["sites"]
            _slm = {
                code: f"{code}  —  {amr_results['site_stats'][code]['site_name']}"
                       f"  ({amr_results['site_stats'][code]['environment_type']})"
                for code in all_sites
            }
            _rev = {v: k for k, v in _slm.items()}
            chosen = st.selectbox(
                "site_search",
                ["Search or select a site..."] + list(_slm.values()),
                label_visibility="collapsed",
                key="home_search",
            )

            # Quick-click site cards
            _card_cols = st.columns(len(all_sites), gap="small")
            quick_pick = None
            for _ci, _code in enumerate(all_sites):
                _s  = amr_results["site_stats"][_code]
                _ch = SITE_COLORS.get(_code, "#475569")
                _rt = ("🔴 High" if _s["mean_mar"] >= 0.4
                       else ("🟡 Mid" if _s["mean_mar"] >= 0.2 else "🟢 Low"))
                with _card_cols[_ci]:
                    st.markdown(f"""
<div style="background:#0d1627;border:1px solid {_ch}33;border-top:3px solid {_ch};
            border-radius:10px;padding:0.65rem 0.4rem;text-align:center;margin-bottom:0.3rem;">
  <div style="font-size:0.73rem;font-weight:700;color:{_ch};">{_code}</div>
  <div style="font-size:0.58rem;color:#475569;margin-top:2px;line-height:1.35;">
    {_s["site_name"].split()[0]}<br>
    <span style="color:{_ch}88;">{_rt}</span>
  </div>
</div>""", unsafe_allow_html=True)
                    if st.button(f"Select {_code}", key=f"qp_{_code}",
                                 use_container_width=True, help=_s["site_name"]):
                        quick_pick = _code

        # Resolve selected site
        sel_code = None
        if quick_pick:
            st.session_state["home_sel"] = quick_pick
        elif chosen != "Search or select a site...":
            st.session_state["home_sel"] = _rev.get(chosen)
        sel_code = st.session_state.get("home_sel")

        # ── Site Detail Panel ──────────────────────────────────────────────────
        if sel_code and sel_code in amr_results["site_stats"]:
            s      = amr_results["site_stats"][sel_code]
            s_col  = SITE_COLORS.get(sel_code, "#00d4ff")
            mar_v  = s["mean_mar"]
            r_lbl  = ("🔴 HIGH RISK" if mar_v >= 0.4
                      else ("🟡 MODERATE RISK" if mar_v >= 0.2 else "🟢 LOW RISK"))
            r_col  = "#ff4d6d" if mar_v >= 0.4 else ("#ffb347" if mar_v >= 0.2 else "#2db88a")

            st.markdown(f"""
<div class="site-detail-panel" style="background:linear-gradient(135deg,rgba(13,22,39,0.98),rgba(7,13,26,0.99));
            border:1px solid {s_col}44; border-left:4px solid {s_col};
            border-radius:14px; position:relative; overflow:hidden;">
  <div style="position:absolute;top:-40px;right:-40px;width:150px;height:150px;
              background:radial-gradient(circle,{s_col}10 0%,transparent 70%);
              border-radius:50%;pointer-events:none;"></div>
  <div style="display:flex;align-items:flex-start;gap:2rem;flex-wrap:wrap;">
    <div style="flex:1;min-width:190px;">
      <div style="font-size:0.68rem;text-transform:uppercase;letter-spacing:0.1em;
                  color:#334155;font-weight:600;margin-bottom:0.3rem;">{sel_code}</div>
      <h2 style="font-size:1.5rem;font-weight:800;color:#e2e8f0;margin:0 0 0.6rem;">{s["site_name"]}</h2>
      <span style="background:{r_col}18;border:1px solid {r_col}55;color:{r_col};
                   padding:0.28rem 0.85rem;border-radius:20px;font-size:0.76rem;font-weight:700;">
        {r_lbl}
      </span>
    </div>
    <div class="site-detail-grid" style="flex:2;min-width:280px;">
      <div>
        <div style="font-size:0.63rem;color:#334155;text-transform:uppercase;
                    letter-spacing:0.07em;margin-bottom:0.25rem;">Environment</div>
        <div style="font-size:0.86rem;font-weight:600;color:#94a3b8;">{s["environment_type"]}</div>
      </div>
      <div>
        <div style="font-size:0.63rem;color:#334155;text-transform:uppercase;
                    letter-spacing:0.07em;margin-bottom:0.25rem;">Isolates</div>
        <div style="font-size:0.86rem;font-weight:700;color:{s_col};">{s["n_isolates"]}</div>
      </div>
      <div>
        <div style="font-size:0.63rem;color:#334155;text-transform:uppercase;
                    letter-spacing:0.07em;margin-bottom:0.25rem;">Mean MAR</div>
        <div style="font-size:0.86rem;font-weight:700;color:{r_col};">{mar_v:.4f}</div>
      </div>
      <div>
        <div style="font-size:0.63rem;color:#334155;text-transform:uppercase;
                    letter-spacing:0.07em;margin-bottom:0.25rem;">Coordinates</div>
        <div style="font-size:0.78rem;color:#64748b;">{s["latitude"]:.4f}°N, {s["longitude"]:.4f}°E</div>
      </div>
      <div>
        <div style="font-size:0.63rem;color:#334155;text-transform:uppercase;
                    letter-spacing:0.07em;margin-bottom:0.25rem;">Weather</div>
        <div style="font-size:0.78rem;color:#64748b;">{s.get("weather","—")}</div>
      </div>
      <div>
        <div style="font-size:0.63rem;color:#334155;text-transform:uppercase;
                    letter-spacing:0.07em;margin-bottom:0.25rem;">Krumperman</div>
        <div style="font-size:0.78rem;font-weight:700;
                    color:{'#ff4d6d' if mar_v >= 0.2 else '#2db88a'};">
          {"Above threshold" if mar_v >= 0.2 else "Below threshold"}</div>
      </div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

            # Site charts
            site_isos = [i for i in amr_results["isolates"] if i["site"] == sel_code]
            if site_isos:
                with st.container(key="page_body_home_charts"):
                    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
                    c1, c2, c3 = st.columns(3, gap="medium")

                    with c1:
                        st.markdown("**Resistance Frequency**")
                        abx_r = {a: sum(1 for i in site_isos if i["sir"].get(a) == "R")
                                 for a in ABX_LIST}
                        fd = pd.DataFrame([
                            {"Drug": a, "Resistant (%)": round(100*v/len(site_isos), 1)}
                            for a, v in abx_r.items()
                        ])
                        fig = px.bar(fd, x="Drug", y="Resistant (%)",
                                     color="Resistant (%)",
                                     color_continuous_scale=["#2db88a", "#ffb347", "#ff4d6d"],
                                     range_color=[0, 100], text="Resistant (%)")
                        fig.update_traces(texttemplate="%{text:.0f}%", textposition="outside",
                                          marker_line_width=0, textfont_size=9)
                        fig.update_layout(**DARK, height=340, showlegend=False,
                                          yaxis_range=[0, 125],
                                          coloraxis_showscale=False, title=None,
                                          xaxis_tickangle=-45,
                                          xaxis_tickfont_size=10,
                                          yaxis_tickfont_size=10)
                        st.plotly_chart(fig, use_container_width=True,
                                        config=PLOTLY_CONFIG)

                    with c2:
                        st.markdown("**MAR Index Distribution**")
                        mv = [i["mar_index"] for i in site_isos]
                        fig = px.histogram(pd.DataFrame({"MAR Index": mv}), x="MAR Index",
                                           nbins=10, color_discrete_sequence=[s_col])
                        fig.add_vline(x=0.2, line_dash="dash", line_color="#ffb347",
                                      annotation_text="0.2",
                                      annotation_font_size=10,
                                      annotation_font_color="#ffb347")
                        fig.add_vline(x=0.5, line_dash="dot", line_color="#ff4d6d",
                                      annotation_text="0.5",
                                      annotation_font_size=10,
                                      annotation_font_color="#ff4d6d")
                        fig.update_layout(**DARK, height=340, title=None,
                                          xaxis_title="MAR Index", yaxis_title="Count",
                                          xaxis_tickfont_size=10,
                                          yaxis_tickfont_size=10)
                        st.plotly_chart(fig, use_container_width=True,
                                        config=PLOTLY_CONFIG)

                    with c3:
                        st.markdown("**Genus Composition**")
                        gc = {}
                        for i in site_isos:
                            gc[i["genus"]] = gc.get(i["genus"], 0) + 1
                        fig = px.pie(
                            pd.DataFrame([{"Genus": k, "N": v} for k, v in gc.items()]),
                            names="Genus", values="N", hole=0.52,
                            color_discrete_sequence=["#2db88a","#00d4ff","#a78bfa",
                                                     "#ffb347","#ff4d6d","#00ff9d"]
                        )
                        fig.update_traces(textposition="inside", textinfo="percent",
                                          textfont_size=10)
                        fig.update_layout(**DARK, height=380, title=None,
                                          showlegend=True,
                                          legend=dict(orientation='h', yanchor='top',
                                                      y=-0.2, xanchor='center', x=0.5,
                                                      font=dict(size=10)))
                        fig.update_layout(margin=dict(l=20, r=20, t=30, b=100))
                        st.plotly_chart(fig, use_container_width=True,
                                        config=PLOTLY_CONFIG)

                    # S/I/R Table
                    st.markdown("**Isolate S/I/R Susceptibility Table**")
                    sir_rows = []
                    for iso in site_isos:
                        row = {"Isolate": iso["id"], "Genus": iso["genus"],
                               "MAR": round(iso["mar_index"], 3)}
                        for a in ABX_LIST:
                            row[a] = iso["sir"].get(a, "—")
                        sir_rows.append(row)
                    sir_df = pd.DataFrame(sir_rows)

                    def _sc(v):
                        if v == "R": return "background-color:#ff4d6d22;color:#ff4d6d;font-weight:700"
                        if v == "I": return "background-color:#ffb34722;color:#ffb347"
                        if v == "S": return "background-color:#2db88a22;color:#2db88a"
                        return ""

                    st.dataframe(sir_df.style.map(_sc, subset=ABX_LIST),
                                 use_container_width=True, hide_index=True, height=300)

                    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
                    n1, n2, n3 = st.columns(3)
                    with n1:
                        if st.button("🗺️ View on Map", use_container_width=True):
                            nav_to("🗺️ Map Atlas")
                    with n2:
                        if st.button("📊 Full Resistance", use_container_width=True):
                            nav_to("📊 Resistance")
                    with n3:
                        if st.button("📈 Dose-Response", use_container_width=True):
                            nav_to("📈 Dose-Response")

    else:
        with st.container(key="page_body_home_empty"):
            st.warning("⚠️ No pipeline data found. Run `python pipeline/main.py` to generate data.")

    st.markdown("""
<div class="site-footer" style="border-top:1px solid #111827;padding:1.4rem 0;
            text-align:center;font-size:0.73rem;">
  <span style="color:#1e293b;">Built with </span>
  <strong style="color:#2d3a4a;">Python · Streamlit · Plotly · Leaflet.js · Cytoscape.js</strong>
  <span style="color:#1e293b;"> &nbsp;·&nbsp; MIT Open Source &nbsp;·&nbsp; KC College Mumbai &nbsp;·&nbsp; 2026</span>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: MAP ATLAS
# ═══════════════════════════════════════════════════════════════════════════════
elif current_page == "🗺️ Map Atlas":
    st.markdown('<div class="section-head"><h2>🗺️ Spatial AMR Map — Mumbai</h2>'
                '<p>Site markers sized by isolate count · 🟢 Low · 🟡 Moderate · 🔴 High MAR risk</p></div>',
                unsafe_allow_html=True)

    with st.container(key="page_body_map"):
        if not amr_results:
            st.error("No data found.")
        else:
            all_sites = amr_results["sites"]
            sel_sites = st.multiselect("Show Sites", all_sites, default=all_sites,
                                       format_func=lambda x: f"{x} · {site_names.get(x,x)}")

            if not sel_sites:
                st.info("Select at least one site above to display the map.")
            else:
                lats = [amr_results["site_stats"][c]["latitude"] for c in sel_sites]
                lons = [amr_results["site_stats"][c]["longitude"] for c in sel_sites]
                center_lat = sum(lats) / len(lats)
                center_lon = sum(lons) / len(lons)

                try:
                    import folium
                    from streamlit_folium import st_folium
                    m = folium.Map(
                        location=[center_lat, center_lon],
                        zoom_start=14 if len(sel_sites) == 1 else 12,
                        tiles=None,
                    )
                    folium.TileLayer(
                        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}",
                        attr="Esri, HERE, Garmin, © OpenStreetMap contributors",
                        name="Dark Gray Canvas",
                        max_zoom=16,
                        control=False,
                    ).add_to(m)
                    folium.TileLayer(
                        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}",
                        attr="Esri",
                        name="Place Labels",
                        overlay=True,
                        max_zoom=16,
                        control=False,
                    ).add_to(m)
                    for code in sel_sites:
                        s = amr_results["site_stats"][code]
                        mv = s["mean_mar"]
                        col = "#ff4d6d" if mv >= 0.4 else ("#ffb347" if mv >= 0.2 else "#00ff9d")
                        badge_fg = "#ffffff" if mv >= 0.4 else "#070d1a"
                        risk = "HIGH RISK" if mv >= 0.4 else ("MODERATE RISK" if mv >= 0.2 else "LOW RISK")
                        popup_html = f"""
<div style="font-family:'Inter',sans-serif;font-size:0.84rem;min-width:210px;padding:4px;color:#0f172a;">
  <b style="font-size:1rem;">{s["site_name"]}</b><br>
  <span style="background:{col};color:{badge_fg};padding:2px 8px;border-radius:10px;
               font-size:0.7rem;font-weight:700;display:inline-block;margin:5px 0;">{risk}</span>
  <table style="width:100%;border-collapse:collapse;font-size:0.79rem;margin-top:3px;">
    <tr><td style="color:#475569;">Environment</td><td><b>{s["environment_type"]}</b></td></tr>
    <tr><td style="color:#475569;">Isolates</td><td><b>{s["n_isolates"]}</b></td></tr>
    <tr><td style="color:#475569;">Mean MAR</td><td><b style="color:{'#d90429' if mv >= 0.4 else ('#b45309' if mv >= 0.2 else '#059669')};">{mv:.3f}</b></td></tr>
  </table>
</div>"""
                        folium.CircleMarker(
                            location=[s["latitude"], s["longitude"]],
                            radius=10 + s["n_isolates"] * 0.35,
                            popup=folium.Popup(popup_html, max_width=270),
                            tooltip=f"{s['site_name']} · MAR {mv:.3f}",
                            color=col, fill=True, fill_color=col,
                            fill_opacity=0.45, weight=2.5,
                        ).add_to(m)
                    if len(sel_sites) > 1:
                        m.fit_bounds([[min(lats), min(lons)], [max(lats), max(lons)]], padding=(40, 40))
                    st_folium(m, use_container_width=True, height=560, returned_objects=[])
                except ImportError:
                    st.info("ℹ️ `streamlit-folium` not installed — showing Plotly fallback.")
                    md = [{"Site": amr_results["site_stats"][c]["site_name"],
                           "Lat": amr_results["site_stats"][c]["latitude"],
                           "Lon": amr_results["site_stats"][c]["longitude"],
                           "MAR Index": amr_results["site_stats"][c]["mean_mar"],
                           "Isolates": amr_results["site_stats"][c]["n_isolates"]}
                          for c in sel_sites]
                    mdf = pd.DataFrame(md)
                    esri_layers = [
                        {
                            "below": "traces",
                            "sourcetype": "raster",
                            "source": [
                                "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}"
                            ],
                        },
                        {
                            "below": "traces",
                            "sourcetype": "raster",
                            "source": [
                                "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}"
                            ],
                        },
                    ]
                    if hasattr(px, "scatter_map"):
                        fig = px.scatter_map(mdf, lat="Lat", lon="Lon", hover_name="Site",
                                             color="MAR Index",
                                             color_continuous_scale=["#00ff9d","#ffb347","#ff4d6d"],
                                             center=dict(lat=center_lat, lon=center_lon),
                                             size="Isolates", size_max=40, zoom=11.5, height=500,
                                             map_style="white-bg")
                        fig.update_layout(map_layers=esri_layers)
                    else:
                        fig = px.scatter_mapbox(mdf, lat="Lat", lon="Lon", hover_name="Site",
                                                color="MAR Index",
                                                color_continuous_scale=["#00ff9d","#ffb347","#ff4d6d"],
                                                center=dict(lat=center_lat, lon=center_lon),
                                                size="Isolates", size_max=40, zoom=11.5, height=500)
                        fig.update_layout(mapbox_style="white-bg", mapbox_layers=esri_layers)
                    fig.update_layout(**DARK,
                                      coloraxis_colorbar=dict(
                                          len=0.6, thickness=15,
                                          title_font_size=11,
                                          tickfont_size=10,
                                          y=0.5))
                    fig.update_layout(margin=dict(l=0, r=0, t=30, b=0))
                    st.plotly_chart(fig, use_container_width=True,
                                    config=PLOTLY_CONFIG)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: RESISTANCE
# ═══════════════════════════════════════════════════════════════════════════════
elif current_page == "📊 Resistance":
    st.markdown('<div class="section-head"><h2>📊 AMR Resistance Profiles</h2>'
                '<p>S/I/R heatmaps · MAR distributions · resistance frequency · statistical tests</p></div>',
                unsafe_allow_html=True)

    with st.container(key="page_body_resistance"):
        sel_sites, sel_abx, sel_genera, mar_range, filtered, scm = render_filters()

        if filtered:
            col1, col2 = st.columns(2, gap="large")
            with col1:
                st.markdown("#### MAR Index Distribution by Site")
                fm = [{"Site": site_names.get(i["site"], i["site"]),
                       "MAR Index": i["mar_index"]} for i in filtered]
                mdf = pd.DataFrame(fm)
                fig = px.violin(mdf, x="Site", y="MAR Index", color="Site",
                                points="all", box=True, color_discrete_map=scm)
                fig.add_hline(y=0.2, line_dash="dash", line_color="#ff4d6d",
                              annotation_text="Krumperman 0.2")
                fig.add_hline(y=0.5, line_dash="dot", line_color="#ffb347",
                              annotation_text="MDR 0.5")
                fig.update_layout(**DARK, height=380, showlegend=False, title=None,
                                  xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True,
                                config={'responsive': True, 'displayModeBar': False})

            with col2:
                st.markdown("#### Resistance Frequency by Antibiotic")
                fd_list = []
                for site in sel_sites:
                    for abx in sel_abx:
                        rate = amr_results["resistance_frequency"].get(site, {}).get(abx, 0) * 100
                        fd_list.append({"Site": site_names.get(site, site),
                                        "Drug": abx, "Resistance (%)": rate})
                fdf = pd.DataFrame(fd_list)
                if not fdf.empty:
                    fig = px.bar(fdf, x="Drug", y="Resistance (%)", color="Site",
                                 barmode="group", color_discrete_map=scm)
                    fig.add_hline(y=50, line_dash="dash", line_color="#ff4d6d",
                                  annotation_text="50%")
                    fig.update_layout(**DARK, height=500, yaxis_range=[0, 110], title=None,
                                      bargap=0.15, bargroupgap=0.08,
                                      xaxis=dict(title=None, tickangle=-45,
                                                 tickfont=dict(size=10), automargin=True),
                                      yaxis=dict(title="Resistance (%)", automargin=True),
                                      legend_title_text="",
                                      legend=dict(orientation='h', yanchor='top',
                                                  y=-0.18, xanchor='center', x=0.5,
                                                  font=dict(size=10),
                                                  traceorder="normal"))
                    fig.update_layout(margin=dict(l=35, r=15, t=35, b=160))
                    st.plotly_chart(fig, use_container_width=True,
                                    config={'responsive': True, 'displayModeBar': False})

            st.markdown("#### S/I/R Susceptibility Matrix")
            hmap = []
            for iso in filtered[:80]:
                row = {"Isolate": iso["id"]}
                for a in sel_abx:
                    row[a] = {"R": 0, "I": 0.5, "S": 1}.get(iso["sir"].get(a, "S"), 1)
                hmap.append(row)
            if hmap:
                hdf = pd.DataFrame(hmap).set_index("Isolate")
                cp = [c for c in sel_abx if c in hdf.columns]
                fig = px.imshow(hdf[cp],
                                color_continuous_scale=["#ff4d6d","#ffb347","#00ff9d"],
                                zmin=0, zmax=1, aspect="auto",
                                height=min(450, max(280, len(hmap)*9+60)),
                                labels=dict(color="S/I/R"))
                fig.update_traces(xgap=2, ygap=1)
                fig.update_coloraxes(colorbar=dict(tickvals=[0,0.5,1],
                                                   ticktext=["R","I","S"], len=0.5))
                fig.update_layout(**DARK, title=f"S/I/R Matrix ({len(hmap)} isolates)",
                                  xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True,
                                config={'responsive': True, 'displayModeBar': False})

            st.divider()
            with st.expander("📐 Statistical Validation (Kruskal-Wallis & Chi-Square)", expanded=False):
                sc1, sc2 = st.columns(2, gap="large")
                with sc1:
                    st.markdown("**Kruskal-Wallis** — Non-parametric ANOVA across sites")
                    kw = amr_results.get("statistics", {}).get("kruskal_wallis", {})
                    if "H" in kw:
                        sig = kw["p"] < 0.05
                        ma, mb = st.columns(2)
                        ma.metric("H Statistic", f"{kw['H']:.3f}")
                        mb.metric("p-value", f"{kw['p']:.4e}")
                        (st.success if sig else st.info)(
                            "✓ Significant site differences (p < 0.05)" if sig
                            else "No significant differences detected"
                        )
                with sc2:
                    st.markdown("**Chi-Square** — Resistance independence per drug")
                    chi = amr_results.get("statistics", {}).get("chi_square", {})
                    chi_rows = [
                        {"Drug": a, "Full Name": ABX_NAMES.get(a, a),
                         "χ²": round(r["chi2"], 3), "p-value": f"{r['p']:.4e}",
                         "Significant?": "✓ YES" if r["p"] < 0.05 else "✗ NO"}
                        for a, r in chi.items() if "chi2" in r
                    ]
                    if chi_rows:
                        st.dataframe(
                            pd.DataFrame(chi_rows).style.map(color_significant, subset=["Significant?"]),
                            use_container_width=True, hide_index=True
                        )


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: DOSE-RESPONSE
# ═══════════════════════════════════════════════════════════════════════════════
elif current_page == "📈 Dose-Response":
    st.markdown('<div class="section-head"><h2>📈 Sigmoidal Dose-Response Curves</h2>'
                '<p>4-Parameter Logistic fits for broth microdilution OD₆₀₀ data · IC₅₀ and MIC₉₀ annotations</p></div>',
                unsafe_allow_html=True)

    with st.container(key="page_body_doseresponse"):
        if not curves_data:
            st.error("No dose-response data. Run the pipeline first.")
        else:
            curves_list = curves_data["curves"]
            isolates_dr = sorted({c["isolate_id"] for c in curves_list})
            fc1, fc2, fc3 = st.columns([2, 2, 2])
            with fc1:
                selected_iso = st.selectbox("Isolate ID", isolates_dr)
            with fc2:
                selected_drug = st.selectbox("Antibiotic", ["CIP","AMP","TET","GEN","MEM"],
                                             format_func=lambda x: f"{x} — {ABX_NAMES.get(x,x)}")
            curve = next((c for c in curves_list
                          if c["isolate_id"] == selected_iso and c["antibiotic"] == selected_drug), None)

            if not curve:
                st.warning(f"No curve found for **{selected_iso}** × **{selected_drug}**.")
            else:
                m1, m2, m3, m4, m5 = st.columns(5)
                m1.metric("Isolate", selected_iso)
                m2.metric("Genus", curve["genus"])
                m3.metric("IC₅₀", f"{curve['ic50']:.3f} µg/mL")
                m4.metric("MIC₉₀", f"{curve['mic']:.3f} µg/mL")
                r2 = curve["r_squared"]
                m5.metric("R²", f"{r2:.4f}", delta="Good fit" if r2 >= 0.85 else "Poor fit",
                          delta_color="normal" if r2 >= 0.85 else "inverse")

                concs_exp = np.array(curve["concentrations"])
                inhib_exp = np.array(curve["inhibition_pct"])
                x_fit = np.logspace(np.log10(max(0.05, concs_exp.min()*0.5)),
                                    np.log10(concs_exp.max()*2), 200)
                y_fit = 100.0 / (1.0 + (curve["ic50"] / x_fit) ** curve["hill"])

                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=np.concatenate([x_fit, x_fit[::-1]]),
                    y=np.concatenate([y_fit+5, (y_fit-5)[::-1]]),
                    fill="toself", fillcolor="rgba(0,212,255,0.06)",
                    line=dict(color="rgba(0,0,0,0)"), showlegend=False, hoverinfo="skip",
                ))
                fig.add_trace(go.Scatter(x=x_fit, y=y_fit, mode="lines", name="4PL Sigmoid",
                                         line=dict(color="#00d4ff", width=3)))
                fig.add_trace(go.Scatter(x=concs_exp, y=inhib_exp, mode="markers",
                                         name="Experimental",
                                         marker=dict(color="#00ff9d", size=10,
                                                     line=dict(color="#fff", width=1.5))))
                fig.add_vline(x=curve["ic50"], line_dash="dash", line_color="#ff4d6d",
                              annotation_text=f"IC₅₀ {curve['ic50']:.2f}",
                              annotation_position="top right")
                fig.add_vline(x=curve["mic"], line_dash="dot", line_color="#ffb347",
                              annotation_text=f"MIC₉₀ {curve['mic']:.2f}",
                              annotation_position="top left")
                fig.update_layout(**DARK, height=460, xaxis_type="log",
                                  xaxis_title="Antibiotic Concentration (µg/mL, log)",
                                  yaxis_title="Growth Inhibition (%)", yaxis_range=[-5, 110],
                                  legend=dict(orientation='h', yanchor='top',
                                              y=-0.2, xanchor='center', x=0.5,
                                              font=dict(size=10)),
                                  title=f"{selected_iso} · {curve['genus']} · {selected_drug}")
                fig.update_layout(margin=dict(b=100))
                st.plotly_chart(fig, use_container_width=True,
                                config={'responsive': True, 'displayModeBar': False})


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: IN SILICO
# ═══════════════════════════════════════════════════════════════════════════════
elif current_page == "💻 In Silico":
    st.markdown('<div class="section-head"><h2>💻 In Silico Genotype–Phenotype Concordance</h2>'
                '<p>NCBI resistance gene predictions mapped against wet-lab disk-diffusion phenotypes</p></div>',
                unsafe_allow_html=True)

    with st.container(key="page_body_insilico"):
        if not insilico_data:
            st.error("No in silico data found.")
        else:
            sd   = insilico_data["summary"]
            recs = insilico_data.get("concordance", [])
            mat  = sum(1 for x in recs if x["result"] == "Match")
            fp   = sum(1 for x in recs if x["result"] == "False_Prediction")
            up   = len(recs) - mat - fp
            tot  = max(len(recs), 1)

            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Overall Concordance", f"{sd['overall_concordance_pct']:.1f}%")
            k2.metric("✅ Matches", mat, delta=f"{100*mat//tot}%")
            k3.metric("⚠️ False Predictions", fp, delta=f"{100*fp//tot}%", delta_color="inverse")
            k4.metric("🔍 Novel Underpredicted", up, delta=f"{100*up//tot}%", delta_color="inverse")

            st.divider()
            c1, c2 = st.columns(2, gap="large")
            with c1:
                st.markdown("#### Concordance by Site")
                scd = [{"Site": k, "Match Rate (%)": v}
                       for k, v in sd.get("by_site", {}).items()]
                if scd:
                    sdf = pd.DataFrame(scd)
                    fig = px.bar(sdf, x="Site", y="Match Rate (%)", color="Site",
                                 color_discrete_map=SITE_COLORS, text="Match Rate (%)")
                    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
                    fig.update_layout(**DARK, height=400, yaxis_range=[0, 115], showlegend=False,
                                      xaxis=dict(tickangle=-45, tickfont=dict(size=10)))
                    st.plotly_chart(fig, use_container_width=True,
                                    config={'responsive': True, 'displayModeBar': False})

            with c2:
                st.markdown("#### Concordance by Genus")
                gcd = [{"Genus": k, "Match Rate (%)": v.get("concordance_pct", 0) if isinstance(v, dict) else v}
                       for k, v in sd.get("by_genus", {}).items()]
                if gcd:
                    gdf = pd.DataFrame(gcd).sort_values("Match Rate (%)")
                    fig = px.bar(gdf, x="Match Rate (%)", y="Genus", orientation="h",
                                 color="Match Rate (%)",
                                 color_continuous_scale=["#ff4d6d","#ffb347","#00ff9d"],
                                 text="Match Rate (%)")
                    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
                    fig.update_layout(**DARK, height=400, xaxis_range=[0, 115], showlegend=False,
                                      coloraxis_showscale=False,
                                      yaxis=dict(tickfont=dict(size=10)))
                    st.plotly_chart(fig, use_container_width=True,
                                    config={'responsive': True, 'displayModeBar': False})

            st.divider()
            with st.expander("🔍 Novel Mismatches — Phenotypic R without matching genotypic prediction",
                             expanded=True):
                novel = sd.get("novel_mismatches", [])
                if novel:
                    st.dataframe(pd.DataFrame(novel), use_container_width=True, hide_index=True)
                    st.caption(f"**{len(novel)} mismatch(es)** — phenotypic resistance unexplained by known resistance genes.")
                else:
                    st.success("✅ All phenotypic resistances are explained by predicted resistance genes.")


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: CONTRIBUTE
# ═══════════════════════════════════════════════════════════════════════════════
elif current_page == "📥 Contribute":
    st.markdown('<div class="section-head"><h2>📥 Researcher AMR Contribution Portal</h2>'
                '<p>Submit environmental isolate disk-diffusion data with CLSI geographic boundary validation</p></div>',
                unsafe_allow_html=True)

    with st.container(key="page_body_contribute"):
        # Prominent Back to Home Button for Mobile/Desktop ease of navigation
        if st.button("⬅ Back to Home Dashboard", use_container_width=True):
            nav_to("🏠 Home")

        col1, col2 = st.columns([1, 1], gap="large")

        with col1:
            st.markdown("#### 📋 Submit New Isolate Record")
            with st.form("submit_form", clear_on_submit=False):
                st.markdown("**Researcher & Authentication**")
                r1, r2 = st.columns(2)
                sub_name  = r1.text_input("Full Name *", placeholder="Dr. A. P. Patil", key="sub_name")
                sub_inst  = r2.text_input("Institution", placeholder="HSNC University", key="sub_inst")
                
                r3, r4 = st.columns(2)
                sub_email = r3.text_input("Email *", placeholder="researcher@hsnc.edu.in", key="sub_email")
                sub_pat = r4.text_input("GitHub Token (PAT) (Optional)", type="password", placeholder="ghp_...", help="Optional. Enter a token to automatically push and open a Pull Request. If skipped, files are saved locally.", key="sub_pat")
                
                st.divider()
                st.markdown("**Sampling Site**")
                s1, s2 = st.columns(2)
                sub_site = s1.text_input("Site Name *", placeholder="Bandra Reclamation", key="sub_site")
                sub_env  = s2.selectbox("Environment", ["Urban sewage creek","Hospital effluent zone",
                                                         "Coastal beach","Domestic canal","Industrial outfall"], key="sub_env")
                p1, p2 = st.columns(2)
                sub_lat = p1.number_input("Latitude *", 18.85, 19.35, 19.04, 0.0001, "%.4f", key="sub_lat")
                sub_lng = p2.number_input("Longitude *", 72.70, 73.15, 72.83, 0.0001, "%.4f", key="sub_lng")
                st.divider()
                st.markdown("**Kirby-Bauer Disk Diameters (mm)**")
                a1,a2,a3,a4 = st.columns(4)
                val_AMP = a1.number_input("AMP", 6, 50, 18, help="Ampicillin 10µg", key="val_AMP")
                val_CIP = a2.number_input("CIP", 6, 50, 22, help="Ciprofloxacin 5µg", key="val_CIP")
                val_TET = a3.number_input("TET", 6, 50, 19, help="Tetracycline 30µg", key="val_TET")
                val_GEN = a4.number_input("GEN", 6, 50, 15, help="Gentamicin 10µg", key="val_GEN")
                a5,a6,a7,a8 = st.columns(4)
                val_CHL = a5.number_input("CHL", 6, 50, 18, help="Chloramphenicol 30µg", key="val_CHL")
                val_CTX = a6.number_input("CTX", 6, 50, 24, help="Cefotaxime 30µg", key="val_CTX")
                val_SXT = a7.number_input("SXT", 6, 50, 16, help="Trimethoprim-Sulfa 25µg", key="val_SXT")
                val_MEM = a8.number_input("MEM", 6, 50, 23, help="Meropenem 10µg", key="val_MEM")
                sub_notes = st.text_area("Field Notes", key="sub_notes")
                submitted = st.form_submit_button("🚀 Submit Contribution", use_container_width=True)
                if submitted:
                    errors = []
                    if not sub_name.strip(): errors.append("Researcher name required.")
                    if not sub_site.strip(): errors.append("Site name required.")
                    if "@" not in sub_email or "." not in sub_email: errors.append("Valid email required.")
                    if errors:
                        for e in errors:
                            st.error(f"❌ {e}")
                    else:
                        # Create the record matching exact validate_contribution.py headers
                        record = {
                            "contributor_name": [sub_name],
                            "institution": [sub_inst],
                            "email": [sub_email],
                            "site_name": [sub_site],
                            "latitude": [sub_lat],
                            "longitude": [sub_lng],
                            "collection_date": [datetime.now().strftime("%Y-%m-%d")],
                            "environment_type": [sub_env],
                            "AMP": [val_AMP],
                            "CIP": [val_CIP],
                            "TET": [val_TET],
                            "GEN": [val_GEN],
                            "CHL": [val_CHL],
                            "CTX": [val_CTX],
                            "SXT": [val_SXT],
                            "MEM": [val_MEM]
                        }
                        
                        try:
                            import pandas as pd
                            df = pd.DataFrame(record)
                            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                            branch_name = f"contrib-{timestamp}"
                            csv_filename = f"contribution_{timestamp}.csv"
                            
                            # Save the CSV locally
                            contributions_dir = os.path.join(os.getcwd(), "data", "contributions")
                            os.makedirs(contributions_dir, exist_ok=True)
                            csv_path = os.path.join(contributions_dir, csv_filename)
                            df.to_csv(csv_path, index=False)
                            
                            csv_content = df.to_csv(index=False)
                            
                            relative_csv_path = os.path.join("data", "contributions", csv_filename)
                            
                            # If no token is provided, skip Git automation and save locally
                            if not sub_pat.strip():
                                st.session_state.local_saved = csv_filename
                                st.session_state.local_csv_data = csv_content
                                st.rerun()
                            
                            # Git automated sequence
                            git_logs = []
                            git_ok = True
                            
                            # Determine current active branch
                            original_branch = "mumap-full-stack-build"
                            try:
                                res = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True, cwd=os.getcwd())
                                if res.returncode == 0 and res.stdout.strip():
                                    original_branch = res.stdout.strip()
                            except Exception:
                                pass
                                
                            # 1. Create and checkout new branch
                            git_logs.append(f"🔄 Creating and checking out branch: {branch_name}")
                            res1 = subprocess.run(["git", "checkout", "-b", branch_name], capture_output=True, text=True, cwd=os.getcwd())
                            if res1.returncode != 0:
                                git_ok = False
                                git_logs.append(f"❌ Failed checkout: {res1.stderr}")
                            else:
                                # 2. Stage the CSV file
                                git_logs.append(f"🔄 Staging file: {relative_csv_path}")
                                res2 = subprocess.run(["git", "add", relative_csv_path], capture_output=True, text=True, cwd=os.getcwd())
                                if res2.returncode != 0:
                                    git_ok = False
                                    git_logs.append(f"❌ Failed staging: {res2.stderr}")
                                    # Clean up checkout
                                    subprocess.run(["git", "checkout", original_branch], capture_output=True, text=True, cwd=os.getcwd())
                                    subprocess.run(["git", "branch", "-D", branch_name], capture_output=True, text=True, cwd=os.getcwd())
                                else:
                                    # 3. Commit
                                    commit_msg = f"Add environmental isolate contribution from {sub_name}"
                                    git_logs.append(f"🔄 Committing: {commit_msg}")
                                    env = os.environ.copy()
                                    env["GIT_AUTHOR_NAME"] = sub_name
                                    env["GIT_AUTHOR_EMAIL"] = sub_email
                                    env["GIT_COMMITTER_NAME"] = sub_name
                                    env["GIT_COMMITTER_EMAIL"] = sub_email
                                    res3 = subprocess.run(["git", "commit", "-m", commit_msg], capture_output=True, text=True, cwd=os.getcwd(), env=env)
                                    if res3.returncode != 0:
                                        git_ok = False
                                        git_logs.append(f"❌ Failed commit: {res3.stderr}")
                                        # Clean up staging/checkout
                                        subprocess.run(["git", "restore", "--staged", relative_csv_path], capture_output=True, text=True, cwd=os.getcwd())
                                        subprocess.run(["git", "checkout", original_branch], capture_output=True, text=True, cwd=os.getcwd())
                                        subprocess.run(["git", "branch", "-D", branch_name], capture_output=True, text=True, cwd=os.getcwd())
                                    else:
                                        # 4. Push to remote
                                        git_logs.append(f"🔄 Pushing branch {branch_name} to remote origin...")
                                        push_url = f"https://{sub_pat.strip()}@github.com/jabirlab/mumap.git"
                                        res4 = subprocess.run(["git", "push", push_url, branch_name], capture_output=True, text=True, cwd=os.getcwd())
                                        
                                        if res4.returncode != 0:
                                            git_ok = False
                                            err_msg = res4.stderr
                                            if sub_pat.strip():
                                                err_msg = err_msg.replace(sub_pat.strip(), "ghp_REDACTED")
                                            git_logs.append(f"❌ Failed push: {err_msg}")
                                            # Clean up commit
                                            subprocess.run(["git", "reset", "--soft", "HEAD~1"], capture_output=True, text=True, cwd=os.getcwd())
                                            subprocess.run(["git", "restore", "--staged", relative_csv_path], capture_output=True, text=True, cwd=os.getcwd())
                                            subprocess.run(["git", "checkout", original_branch], capture_output=True, text=True, cwd=os.getcwd())
                                            subprocess.run(["git", "branch", "-D", branch_name], capture_output=True, text=True, cwd=os.getcwd())
                                        else:
                                            git_logs.append("✅ Branch pushed successfully!")
                                            
                                            # 5. Return local workspace to original branch
                                            subprocess.run(["git", "checkout", original_branch], capture_output=True, text=True, cwd=os.getcwd())
                                            git_logs.append(f"🔄 Local workspace returned back to active branch '{original_branch}'.")
                                            
                            if git_ok:
                                st.session_state.pr_url = f"https://github.com/jabirlab/mumap/pull/new/{branch_name}"
                                st.session_state.git_logs = git_logs
                                st.rerun()
                            else:
                                # Push failed (e.g. 403 or other git errors). Instead of failing completely, save locally!
                                st.session_state.local_saved = csv_filename
                                st.session_state.local_csv_data = csv_content
                                st.session_state.git_logs = git_logs
                                st.rerun()
                        except Exception as ex:
                            st.error(f"❌ Error during submission: {str(ex)}")

        with col2:
            st.markdown("#### 🌿 GitHub PR Automated Sync Status")
            
            # If there is a PR URL in the session state, show the big glowing PR button!
            if "pr_url" in st.session_state and st.session_state.pr_url:
                st.success("🎉 Contribution branch pushed to GitHub successfully!")
                
                # Glowing action button
                st.markdown(f"""
                <a href="{st.session_state.pr_url}" target="_blank" style="text-decoration:none;">
                    <div style="background:linear-gradient(135deg,#00d4ff,#0099bb);
                                color:#070d1a; border-radius:10px; font-weight:bold;
                                padding:1rem; text-align:center; font-size:1.15rem;
                                box-shadow:0 0 20px rgba(0,212,255,0.4);
                                margin-bottom:1.5rem; transition:all 0.3s ease;">
                        🚀 Open Pull Request on GitHub
                    </div>
                </a>
                """, unsafe_allow_html=True)
                
                st.markdown("""
                **What happens next?**
                1. Clicking the button above pre-fills a Pull Request directly on your **`jabirlab/mumap`** repository.
                2. When the PR is created, the **validate_contribution.yml** GitHub Actions workflow will automatically run.
                3. The automated test checks the coordinate bounds, email format, collection dates, and zone diameters.
                4. Once the checks pass, you can click **Merge** on GitHub to integrate it permanently!
                """)
                
                if "git_logs" in st.session_state and st.session_state.git_logs:
                    with st.expander("🛠️ Git Execution Logs", expanded=True):
                        for log in st.session_state.git_logs:
                            st.code(log)
                
                if st.button("🔄 Submit Another Record", use_container_width=True):
                    del st.session_state.pr_url
                    if "git_logs" in st.session_state:
                        del st.session_state.git_logs
                    st.rerun()
                    
            elif "local_saved" in st.session_state:
                # Check if there were any push failures
                if "git_logs" in st.session_state and st.session_state.git_logs:
                    st.warning("⚠️ GitHub Push Failed or Skipped")
                else:
                    st.info("💾 Saved Locally")
                    
                st.success(f"Isolate data successfully saved in the repository under: `data/contributions/{st.session_state.local_saved}`")
                
                # Offer download button
                st.download_button(
                    label="📥 Download Staged CSV File",
                    data=st.session_state.local_csv_data,
                    file_name=st.session_state.local_saved,
                    mime="text/csv",
                    use_container_width=True
                )
                
                st.markdown("""
                **What to do next?**
                * **How to open a direct Pull Request on GitHub**:
                  1. Download your staged CSV file using the **📥 Download Staged CSV File** button above.
                  2. Go to the project's GitHub repository at [github.com/jabirlab/mumap](https://github.com/jabirlab/mumap).
                  3. Fork the repository and upload your downloaded CSV file under the `data/contributions/` directory.
                  4. Open a Pull Request from your fork back to the main repository to submit your data!
                * **Or Submit via Email**:
                  * Email the downloaded CSV directly to **imjabirhussain@gmail.com** for direct manual integration.
                
                *For any questions, support, or direct help, contact **imjabirhussain@gmail.com**.*
                """)
                
                if "git_logs" in st.session_state and st.session_state.git_logs:
                    with st.expander("🛠️ Git Execution Logs", expanded=True):
                        for log in st.session_state.git_logs:
                            st.code(log)
                            
                if st.button("🔄 Submit Another Record", use_container_width=True):
                    del st.session_state.local_saved
                    if "local_csv_data" in st.session_state:
                        del st.session_state.local_csv_data
                    if "git_logs" in st.session_state:
                        del st.session_state.git_logs
                    st.rerun()
            else:
                st.info("💡 Staged submissions are now integrated directly with Git. "
                        "When you submit a record on the left, the app automatically writes the CSV data locally, "
                        "creates a new git branch, commits it, and pushes it to your GitHub repository (**jabirlab/mumap**). "
                        "It will then surface a direct 1-click button to open a Pull Request!")
                st.markdown("""
                **Benefits of this integration:**
                - **No local admin passwords** needed anymore!
                - Automatically triggers your **automated testing workflows** on GitHub.
                - Allows transparent tracking of contributions via pull requests.
                - **Anyone can submit** locally without credentials—data is stored as a CSV in your workspace.
                
                **How anyone can Pull Request directly:**
                1. Submit the form on the left to save the CSV data locally.
                2. If you don't have write access to push directly, click **Download Staged CSV File**.
                3. Go to [github.com/jabirlab/mumap](https://github.com/jabirlab/mumap) to upload it to the `data/contributions/` folder in a Fork and open a **Pull Request**.
                4. Alternatively, email the CSV file to **imjabirhussain@gmail.com**!
                
                *For any questions, support, or direct help, contact **imjabirhussain@gmail.com**.*
                """)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: ABOUT
# ═══════════════════════════════════════════════════════════════════════════════
elif current_page == "ℹ️ About":
    st.markdown('<div class="section-head"><h2>ℹ️ About MUMAP</h2>'
                '<p>Mumbai Urban Microbiome Atlas Project · Science Honors Program 2026</p></div>',
                unsafe_allow_html=True)

    with st.container(key="page_body_about"):
        st.markdown("""
<div style="background:linear-gradient(135deg,rgba(13,22,39,0.98),rgba(7,13,26,0.99));
            border:1px solid #1a2840; border-left:4px solid #00d4ff;
            border-radius:14px; padding:1.5rem 1.75rem; margin-bottom:1.25rem;">
  <h3 style="margin:0 0 0.5rem; color:#e2e8f0; font-size:1.15rem;">
    🦠 Project Overview
  </h3>
  <p style="margin:0; color:#94a3b8; font-size:0.9rem; line-height:1.65;">
    <strong style="color:#e2e8f0;">MUMAP (Mumbai Urban Microbiome Atlas Project)</strong> is an open-source
    environmental antimicrobial resistance (AMR) surveillance platform mapping resistance hotspots across
    <strong style="color:#2db88a;">7 sampling sites</strong> in Mumbai (Mahim Creek, Nair Hospital effluent zones,
    and Girgaon Beach) spanning <strong style="color:#00d4ff;">140 bacterial isolates</strong> tested against
    <strong style="color:#a78bfa;">8 antibiotics</strong> (AMP, CIP, TET, GEN, CHL, CTX, SXT, MEM).
  </p>
</div>
""", unsafe_allow_html=True)

        c1, c2 = st.columns(2, gap="large")
        with c1:
            st.markdown("#### 🧪 Phenotypic & Statistical Methods")
            st.markdown("""
- **Kirby-Bauer Disk Diffusion:** Zone diameters interpreted into **Susceptible (S)**, **Intermediate (I)**, and **Resistant (R)** categories using CLSI M100 breakpoints.
- **MAR Index (Krumperman, 1983):** Computed as resistant antibiotics divided by total antibiotics tested (8). Values **> 0.2** indicate high-risk selective-pressure environments; **≥ 0.5** flags multi-drug resistance (MDR).
- **Statistical Testing:** Non-parametric **Kruskal-Wallis** tests compare MAR distributions across sampling sites, alongside per-drug **Chi-Square** independence tests.
            """)

        with c2:
            st.markdown("#### 📈 Pharmacodynamic & In Silico Analysis")
            st.markdown("""
- **4PL Sigmoidal Dose-Response:** Broth microdilution OD₆₀₀ readings across antibiotic dilution series are normalized to % inhibition and fitted using non-linear least squares (`scipy.optimize.curve_fit`) to derive **IC₅₀**, **MIC₉₀**, Hill slope, and **R²**.
- **In Silico Concordance:** Predicted resistance genes are cross-referenced against wet-lab Kirby-Bauer phenotypes to highlight **matches**, **false predictions**, and **novel unexplained resistances**.
- **Community Contributions:** Researchers can submit validated isolate records (with Mumbai GPS bounds and CLSI zone inputs) via the **Contribute** page.
            """)

        st.divider()

        a1, a2 = st.columns(2, gap="large")
        with a1:
            st.markdown("#### 👨‍🔬 Investigator & Affiliation")
            st.markdown("""
- **Program:** Science Honors Program (2026)
- **Investigator:** **Jabir Hussain**
- **Degree:** BSc Microbiology
- **College:** KC College, Churchgate
- **University:** HSNC University, Mumbai
            """)

        with a2:
            st.markdown("#### 🌐 Open Source & Contact")
            st.markdown("""
- **Repository:** [github.com/jabirlab/mumap](https://github.com/jabirlab/mumap)
- **License:** MIT Open Source
- **Contact / Support:** [imjabirhussain@gmail.com](mailto:imjabirhussain@gmail.com)
- **Stack:** Python · Streamlit · Plotly · Folium · Esri Dark Gray Canvas
            """)

        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
        b1, b2, b3 = st.columns(3)
        with b1:
            if st.button("🏠 Back to Home", use_container_width=True):
                nav_to("🏠 Home")
        with b2:
            if st.button("🗺️ Open Map Atlas", use_container_width=True):
                nav_to("🗺️ Map Atlas")
        with b3:
            if st.button("📥 Contribute Data", use_container_width=True):
                nav_to("📥 Contribute")
