"""Custom clinical CSS and reusable UI components."""

import streamlit as st


def inject_clinical_css() -> None:
    """Apply a responsive, polished healthcare SaaS visual system."""
    st.markdown(
        """
        <style>
        :root {
            --hs-ink: #102A43;
            --hs-muted: #627D98;
            --hs-blue: #1677C8;
            --hs-blue-dark: #0B5CAD;
            --hs-teal: #0F9D91;
            --hs-line: #E3EDF5;
            --hs-surface: #FFFFFF;
            --hs-bg: #F4F8FC;
        }
        html, body, [class*="css"] { font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
        .stApp { background: radial-gradient(circle at 82% 0%, #EAF5FF 0, transparent 27rem), var(--hs-bg); color: var(--hs-ink); }
        [data-testid="stHeader"] { background: rgba(244,248,252,.82); }
        .block-container { max-width: 1440px; padding-top: 2rem; padding-bottom: 3rem; }
        section[data-testid="stSidebar"] { background: linear-gradient(180deg,#FFFFFF 0%,#F7FBFF 100%); border-right: 1px solid var(--hs-line); }
        section[data-testid="stSidebar"] > div { padding-top: 1.2rem; }
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: var(--hs-muted); }
        h1, h2, h3 { color: var(--hs-ink); letter-spacing: -.035em; }
        h1 { font-weight: 800 !important; }
        h2, h3 { font-weight: 750 !important; }
        [data-testid="stMetric"] { background: #fff; border: 1px solid var(--hs-line); border-radius: 18px; padding: 1rem 1.15rem; box-shadow: 0 8px 24px rgba(16,42,67,.045); }
        [data-testid="stMetricLabel"] { color: var(--hs-muted); font-weight: 650; }
        [data-testid="stMetricValue"] { color: var(--hs-ink); font-weight: 800; }
        .hs-brand { display:flex; align-items:center; gap:.65rem; padding:.35rem .2rem 1rem; border-bottom:1px solid var(--hs-line); margin-bottom:1rem; }
        .hs-brand-mark { width:42px; height:42px; border-radius:14px; display:grid; place-items:center; color:#fff; font-size:1.35rem; background:linear-gradient(135deg,#1685D8,#12A99A); box-shadow:0 8px 18px rgba(22,119,200,.22); }
        .hs-brand-name { font-size:1.12rem; font-weight:850; color:var(--hs-ink); line-height:1.1; }
        .hs-brand-tag { font-size:.72rem; color:var(--hs-muted); margin-top:.2rem; }
        .hs-hero { position:relative; overflow:hidden; background:linear-gradient(115deg,#0B5CAD 0%,#1685D8 58%,#14A99A 130%); color:#fff; border-radius:24px; padding:1.65rem 1.8rem; margin:.2rem 0 1.35rem; box-shadow:0 14px 34px rgba(11,92,173,.16); }
        .hs-hero:after { content:""; position:absolute; width:240px; height:240px; right:-60px; top:-115px; border:1px solid rgba(255,255,255,.2); border-radius:50%; box-shadow:0 0 0 28px rgba(255,255,255,.05),0 0 0 58px rgba(255,255,255,.04); }
        .hs-hero h2 { color:#fff !important; margin:0 0 .35rem; font-size:1.65rem; }
        .hs-hero p { color:rgba(255,255,255,.88); margin:0; max-width:650px; }
        .hs-card { background:var(--hs-surface); border:1px solid var(--hs-line); border-radius:18px; padding:1.2rem 1.35rem; box-shadow:0 8px 24px rgba(16,42,67,.045); margin-bottom:1rem; }
        .hs-card-title { font-size:.78rem; font-weight:750; color:var(--hs-muted); text-transform:uppercase; letter-spacing:.07em; margin-bottom:.4rem; }
        .hs-card-value { font-size:1.8rem; font-weight:850; color:var(--hs-ink); line-height:1.2; }
        .hs-card-sub { font-size:.84rem; color:var(--hs-muted); margin-top:.3rem; }
        .hs-badge-normal,.hs-badge-borderline,.hs-badge-high { display:inline-block; padding:.18rem .62rem; border-radius:999px; font-size:.76rem; font-weight:700; }
        .hs-badge-normal { background:#E8F8F2; color:#087F5B; border:1px solid #B7E8D5; }
        .hs-badge-borderline { background:#FFF7E6; color:#A15C00; border:1px solid #F8D99A; }
        .hs-badge-high { background:#FFF0F0; color:#B42318; border:1px solid #F5C2C0; }
        .hs-disclaimer { background:#EFF8FF; border:1px solid #C7E5FA; border-left:4px solid var(--hs-blue); border-radius:12px; padding:.8rem 1rem; font-size:.82rem; color:#16466D; margin-bottom:1.1rem; }
        .hs-sos-banner { background:linear-gradient(120deg,#D92D20,#B42318); color:#fff; border-radius:18px; padding:1.3rem 1.5rem; margin-bottom:1rem; box-shadow:0 8px 24px rgba(180,35,24,.16); }
        .hs-sos-card { background:#FFF7F6; border:1px solid #F5C8C4; border-radius:16px; padding:1.1rem 1.25rem; margin-bottom:.9rem; }
        .stButton > button, .stLinkButton > a { border-radius:11px; font-weight:650; transition:all .18s ease; }
        .stButton > button[kind="primary"] { background:linear-gradient(135deg,#1677C8,#0B5CAD); border:0; box-shadow:0 5px 13px rgba(22,119,200,.17); }
        .stButton > button[kind="primary"]:hover { background:linear-gradient(135deg,#0B5CAD,#084B8A); transform:translateY(-1px); }
        .stTextInput input, .stTextArea textarea, .stNumberInput input, .stDateInput input, .stTimeInput input { border-radius:10px; }
        [data-testid="stForm"], [data-testid="stExpander"] { border-color:var(--hs-line); border-radius:15px; }
        [data-baseweb="tab-list"] { gap:.35rem; }
        [data-baseweb="tab"] { border-radius:10px 10px 0 0; font-weight:650; }
        div[data-testid="stAlert"] { border-radius:12px; }
        @media (max-width: 760px) {
            .block-container { padding:1rem .9rem 2rem; }
            .hs-hero { padding:1.2rem; border-radius:18px; }
            .hs-hero h2 { font-size:1.35rem; }
            .hs-card { padding:1rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_disclaimer() -> None:
    """Render a clear medical safety disclaimer."""
    st.markdown(
        """
        <div class="hs-disclaimer">
            <strong>Health information only:</strong> HealthSphere AI supports personal organization and general education. It does not diagnose, prescribe, or replace a licensed healthcare professional. For urgent symptoms or an emergency, contact local emergency services.
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(title: str, value: str, subtitle: str = "", badge_html: str = "") -> None:
    """Render a compact clinical metric card."""
    st.markdown(
        f"""
        <div class="hs-card">
            <div class="hs-card-title">{title}</div>
            <div class="hs-card-value">{value}</div>
            <div class="hs-card-sub">{subtitle} {badge_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
