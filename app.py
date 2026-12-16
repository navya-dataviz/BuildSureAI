
import json
import tempfile
from pathlib import Path
from collections import Counter

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from ultralytics import YOLO
from PIL import Image

from agents.site_risk_agent import SiteRiskAgent
from agents.milestone3_workflow import Milestone3Workflow
from agents.milestone3_dashboard import render_milestone3_dashboard
from agents.milestone4_dashboard import render_milestone4_dashboard
from worker_safety_monitor import monitor_workers
from safety_alert_agent import generate_safety_alerts


# =========================================================
# 1. CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="BuildSure AI | Construction Risk Intelligence",
    page_icon="🦺",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = (
    BASE_DIR / "runs" / "site_risk" /
    "yolov8n_full_training" / "weights" / "best.pt"
)

DATA_PATH = BASE_DIR / "data" / "site_monitoring_sample.csv"

WORKER_REPORT_PATH = (
    BASE_DIR / "outputs" / "worker_monitoring" /
    "worker_safety_report.json"
)

ALERT_REPORT_PATH = (
    BASE_DIR / "outputs" / "safety_alerts" /
    "safety_alert_report.json"
)

REPORTS_DIR = BASE_DIR / "reports"

WORKER_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
ALERT_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

agent = SiteRiskAgent()

INK = "#0a0f18"
PANEL = "#121a27"
PANEL_RAISED = "#182231"
LINE = "#243246"
TEXT = "#e7ecf3"
MUTED = "#94a3b8"
HI_VIS = "#ffb81c"

RISK_COLORS = {
    "Low": "#3fb27f",
    "Medium": "#e0c341",
    "High": "#f2713b",
    "Critical": "#d6384a",
}

SEVERITY_COLORS = {
    "CRITICAL": "#d6384a",
    "HIGH": "#f2713b",
    "MEDIUM": "#e0c341",
    "LOW": "#3fb27f",
}


# =========================================================
# 2. REPORT FALLBACK DATA
# Used only when report files do not exist.
# =========================================================
SAMPLE_WORKERS = [
    {"worker_id": 1, "helmet": "PPE detected", "safety_vest": "PPE detected",
     "mask": "Unknown", "violations": [], "status": "NEEDS REVIEW"},
    {"worker_id": 2, "helmet": "PPE detected", "safety_vest": "Unknown",
     "mask": "Violation detected", "violations": ["Missing Mask"], "status": "UNSAFE"},
    {"worker_id": 3, "helmet": "PPE detected", "safety_vest": "PPE detected",
     "mask": "Unknown", "violations": [], "status": "NEEDS REVIEW"},
    {"worker_id": 4, "helmet": "PPE detected", "safety_vest": "Unknown",
     "mask": "Unknown", "violations": [], "status": "NEEDS REVIEW"},
    {"worker_id": 5, "helmet": "PPE detected", "safety_vest": "Unknown",
     "mask": "Violation detected", "violations": ["Missing Mask"], "status": "UNSAFE"},
    {"worker_id": 6, "helmet": "PPE detected", "safety_vest": "Unknown",
     "mask": "Violation detected", "violations": ["Missing Mask"], "status": "UNSAFE"},
    {"worker_id": 7, "helmet": "PPE detected", "safety_vest": "Unknown",
     "mask": "Unknown", "violations": [], "status": "NEEDS REVIEW"},
    {"worker_id": 8, "helmet": "PPE detected", "safety_vest": "Unknown",
     "mask": "Violation detected", "violations": ["Missing Mask"], "status": "UNSAFE"},
    {"worker_id": 9, "helmet": "PPE detected", "safety_vest": "Unknown",
     "mask": "Unknown", "violations": [], "status": "NEEDS REVIEW"},
    {"worker_id": 10, "helmet": "PPE detected", "safety_vest": "PPE detected",
     "mask": "Unknown", "violations": [], "status": "NEEDS REVIEW"},
    {"worker_id": 11, "helmet": "PPE detected", "safety_vest": "Unknown",
     "mask": "Violation detected", "violations": ["Missing Mask"], "status": "UNSAFE"},
]

SAMPLE_ALERT_REPORT = {
    "generated_at": "2026-11-22T22:07:05+05:30",
    "total_alerts": 5,
    "critical_alerts": 0,
    "high_alerts": 0,
    "medium_alerts": 5,
    "total_reviews": 11,
    "alerts": [
        {"alert_id": "ALERT-001", "timestamp": "2026-11-22T22:07:05+05:30",
         "worker_id": 2, "violation": "Missing Mask", "severity": "MEDIUM",
         "message": "Worker detected without a required mask.", "status": "OPEN"},
        {"alert_id": "ALERT-002", "timestamp": "2026-11-22T22:07:05+05:30",
         "worker_id": 5, "violation": "Missing Mask", "severity": "MEDIUM",
         "message": "Worker detected without a required mask.", "status": "OPEN"},
        {"alert_id": "ALERT-003", "timestamp": "2026-11-22T22:07:05+05:30",
         "worker_id": 6, "violation": "Missing Mask", "severity": "MEDIUM",
         "message": "Worker detected without a required mask.", "status": "OPEN"},
        {"alert_id": "ALERT-004", "timestamp": "2026-11-22T22:07:05+05:30",
         "worker_id": 8, "violation": "Missing Mask", "severity": "MEDIUM",
         "message": "Worker detected without a required mask.", "status": "OPEN"},
        {"alert_id": "ALERT-005", "timestamp": "2026-11-22T22:07:05+05:30",
         "worker_id": 11, "violation": "Missing Mask", "severity": "MEDIUM",
         "message": "Worker detected without a required mask.", "status": "OPEN"},
    ],
    "review_items": [
        {"worker_id": 1, "review_required_for": ["mask"], "status": "PENDING REVIEW"},
        {"worker_id": 2, "review_required_for": ["safety_vest"], "status": "PENDING REVIEW"},
        {"worker_id": 3, "review_required_for": ["mask"], "status": "PENDING REVIEW"},
        {"worker_id": 4, "review_required_for": ["safety_vest", "mask"], "status": "PENDING REVIEW"},
        {"worker_id": 5, "review_required_for": ["safety_vest"], "status": "PENDING REVIEW"},
        {"worker_id": 6, "review_required_for": ["safety_vest"], "status": "PENDING REVIEW"},
        {"worker_id": 7, "review_required_for": ["safety_vest", "mask"], "status": "PENDING REVIEW"},
        {"worker_id": 8, "review_required_for": ["safety_vest"], "status": "PENDING REVIEW"},
        {"worker_id": 9, "review_required_for": ["safety_vest", "mask"], "status": "PENDING REVIEW"},
        {"worker_id": 10, "review_required_for": ["mask"], "status": "PENDING REVIEW"},
        {"worker_id": 11, "review_required_for": ["safety_vest"], "status": "PENDING REVIEW"},
    ],
}


# =========================================================
# 3. STYLING
# =========================================================
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700&family=Barlow+Semi+Condensed:wght@500;600;700&display=swap');

:root {{
 --ink:{INK};
 --panel:{PANEL};
 --raised:{PANEL_RAISED};
 --line:{LINE};
 --text:{TEXT};
 --muted:{MUTED};
 --amber:{HI_VIS};
}}

html, body, .stApp, [class*="css"] {{
 font-family:'Barlow',system-ui,sans-serif;
}}

.stApp {{
 background:var(--ink);
 color:var(--text);
}}

.block-container {{
 padding-top:1.6rem;
 padding-bottom:3rem;
 max-width:1440px;
}}

header[data-testid="stHeader"] {{
 background:transparent;
}}

#MainMenu, footer {{
 visibility:hidden;
}}

h1,h2,h3,h4,h5 {{
 font-family:'Barlow Semi Condensed',sans-serif!important;
 color:var(--text)!important;
}}

p,li,label {{
 color:#cdd6e3;
 line-height:1.6;
}}

hr {{
 border-color:var(--line)!important;
}}

.hero {{
 background:var(--panel);
 border:1px solid var(--line);
 border-radius:10px;
 overflow:hidden;
 margin-bottom:1.6rem;
}}

.hero-tape {{
 height:9px;
 background:repeating-linear-gradient(-45deg,var(--amber) 0 14px,#11161f 14px 28px);
}}

.hero-body {{
 padding:22px 28px 24px;
}}

.main-title {{
 font-family:'Barlow Semi Condensed',sans-serif;
 color:white;
 font-size:40px;
 font-weight:700;
 line-height:1.1;
}}

.subtitle {{
 color:var(--muted);
 font-size:15px;
 margin-top:10px;
}}

.section-title {{
 font-family:'Barlow Semi Condensed',sans-serif;
 color:var(--text);
 font-size:21px;
 font-weight:600;
 margin:1.2rem 0 .9rem;
 padding-left:12px;
 border-left:4px solid var(--amber);
}}

.metric-card {{
 background:var(--panel);
 padding:18px 20px;
 border:1px solid var(--line);
 border-radius:8px;
 min-height:118px;
}}

.metric-label {{
 font-size:14px;
 color:var(--muted);
 font-weight:500;
}}

.metric-value {{
 font-family:'Barlow Semi Condensed',sans-serif;
 font-size:36px;
 font-weight:700;
 color:white;
 margin-top:12px;
 line-height:1;
}}

.metric-orange {{
 border-top:4px solid var(--amber);
}}

.metric-red {{
 border-top:4px solid #d6384a;
}}

.metric-blue {{
 border-top:4px solid #5aa9e6;
}}

.metric-grey {{
 border-top:4px solid #7b8aa0;
}}

.feature-card {{
 background:var(--panel);
 border:1px solid var(--line);
 border-radius:8px;
 padding:20px 24px;
 margin-bottom:1.4rem;
}}

.feature-grid {{
 display:grid;
 grid-template-columns:repeat(2,minmax(0,1fr));
 column-gap:32px;
}}

.feature-item {{
 color:#cdd6e3;
 padding:9px 0;
 border-top:1px solid var(--line);
}}

.feature-dot {{
 display:inline-block;
 width:8px;
 height:8px;
 background:var(--amber);
 margin-right:12px;
}}

div[data-testid="stMetric"] {{
 background:var(--panel);
 border:1px solid var(--line);
 border-radius:8px;
 padding:14px 17px;
}}

div[data-testid="stMetricValue"] {{
 color:white!important;
 font-family:'Barlow Semi Condensed',sans-serif;
 font-weight:700;
}}

div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] p {{
 color:var(--muted)!important;
}}

div[data-testid="stTabs"] [role="tablist"] {{
 gap:6px;
 border-bottom:1px solid var(--line);
}}

div[data-testid="stTabs"] button {{
 color:var(--muted)!important;
 font-weight:600;
 font-size:14px;
 padding:10px 12px;
}}

div[data-testid="stTabs"] button[aria-selected="true"] {{
 color:white!important;
}}

div[data-baseweb="tab-highlight"] {{
 background:var(--amber)!important;
 height:3px!important;
}}

section[data-testid="stSidebar"] {{
 background:#0d1420;
 border-right:1px solid var(--line);
}}

section[data-testid="stSidebar"] * {{
 color:var(--text);
}}

.stSelectbox div[data-baseweb="select"]>div,
.stTextInput input,
.stNumberInput input,
.stTextArea textarea {{
 background:var(--raised)!important;
 color:white!important;
 border:1px solid var(--line)!important;
}}

section[data-testid="stFileUploaderDropzone"] {{
 background:var(--panel);
 border:1.5px dashed #3b4f6b;
 border-radius:10px;
}}

.stButton>button,
.stDownloadButton>button {{
 border-radius:8px;
 font-weight:600;
 background:var(--raised);
 color:var(--text);
 border:1px solid #3b4f6b;
}}

.stButton>button:hover,
.stDownloadButton>button:hover {{
 border-color:var(--amber);
 color:white;
}}

div[data-testid="stDataFrame"],
div[data-testid="stExpander"] {{
 border:1px solid var(--line);
 border-radius:8px;
}}

div[data-testid="stAlert"] {{
 border-radius:8px;
 border:1px solid var(--line);
}}

.stCaption,[data-testid="stCaptionContainer"] {{
 color:#8696ad!important;
}}

@media(max-width:720px) {{
 .feature-grid {{
  grid-template-columns:1fr;
 }}
 .main-title {{
  font-size:30px;
 }}
}}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 4. DATA HELPERS
# =========================================================
@st.cache_data
def load_site_data(path):
    return pd.read_csv(path)


@st.cache_resource
def load_model(path):
    return YOLO(path)


def load_json_if_available(path):
    if not path.exists():
        return None

    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError) as exc:
        st.warning(f"Could not read {path.name}: {exc}")
        return None


def make_site_assessments(df):
    rows = []

    for _, row in df.iterrows():
        assessment = agent.assess(row.to_dict())

        rows.append({
            "Site ID": row["site_id"],
            "Site": row["site_name"],
            "Workers": int(row["workers_present"]),
            "Hazards": len(assessment["hazards"]),
            "Risk Score": assessment["score"],
            "Risk Level": assessment["risk_level"],
        })

    return pd.DataFrame(rows)


def metric_card(label, value, style):
    st.markdown(
        f'<div class="metric-card {style}">'
        f'<div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def show_site_features():
    features = [
        "Construction Site Risk Map",
        "High-Risk Zone Identification",
        "Environmental Risk Tracking",
        "Risk Heatmap",
        "Hazard Detection Panel",
        "Equipment Risk Monitoring",
        "Site Activity Monitoring",
        "AI Risk Recommendations",
    ]

    items = "".join(
        f'<div class="feature-item"><span class="feature-dot"></span>{item}</div>'
        for item in features
    )

    st.markdown(
        f'<div class="feature-card"><h3>Site Risk Features</h3>'
        f'<div class="feature-grid">{items}</div></div>',
        unsafe_allow_html=True,
    )


def show_correlation_heatmap(site_df, site_summary):
    st.markdown(
        '<div class="section-title">Environmental Risk Correlation</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Relationship between site conditions and the agent-calculated risk score."
    )

    numeric_columns = [
        "workers_present",
        "temperature_c",
        "wind_speed_kmh",
        "dust_level_ug_m3",
        "noise_db",
        "rainfall_mm",
    ]

    available = [
        col for col in numeric_columns
        if col in site_df.columns
    ]

    if len(available) < 2 or len(site_df) < 2:
        st.info(
            "At least two observations and two numeric monitoring variables are required."
        )
        return

    corr_data = site_df[available].apply(
        pd.to_numeric,
        errors="coerce"
    ).copy()

    corr_data["Risk Score"] = pd.to_numeric(
        site_summary["Risk Score"],
        errors="coerce"
    ).values

    corr_data = corr_data.dropna(axis=1, how="all")
    corr = corr_data.corr()

    names = {
        "workers_present": "Workers",
        "temperature_c": "Temperature",
        "wind_speed_kmh": "Wind Speed",
        "dust_level_ug_m3": "Dust Level",
        "noise_db": "Noise",
        "rainfall_mm": "Rainfall",
        "Risk Score": "Risk Score",
    }

    corr = corr.rename(index=names, columns=names)

    text_values = [
        ["N/A" if pd.isna(v) else f"{v:.2f}" for v in row]
        for row in corr.values
    ]

    fig = go.Figure(
        go.Heatmap(
            z=corr.fillna(0).values,
            x=corr.columns,
            y=corr.index,
            text=text_values,
            texttemplate="%{text}",
            textfont=dict(color=TEXT, size=12),
            xgap=3,
            ygap=3,
            colorscale=[
                [0, "#d6384a"],
                [0.25, "#7d3443"],
                [0.5, "#1b2636"],
                [0.75, "#2c6a99"],
                [1, "#5aa9e6"]
            ],
            zmin=-1,
            zmax=1,
            zmid=0,
            colorbar=dict(
                title="Correlation",
                tickvals=[-1, -.5, 0, .5, 1]
            ),
            hovertemplate=(
                "<b>%{y}</b> vs <b>%{x}</b>"
                "<br>Correlation: %{z:.2f}<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        title="Environmental Risk Correlation Heatmap",
        height=540,
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font=dict(color=TEXT),
        margin=dict(l=90, r=30, t=70, b=90),
        xaxis=dict(tickangle=-30),
        yaxis=dict(autorange="reversed"),
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Pearson correlation measures linear association, not causation. "
        "N/A means insufficient variation or data."
    )


def make_worker_dataframe(workers):
    df = pd.DataFrame(workers)

    if df.empty:
        return df

    if "violations" in df.columns:
        df["Confirmed Violations"] = df["violations"].apply(
            lambda values: (
                ", ".join(values)
                if isinstance(values, list)
                else str(values or "")
            )
        )

    return df


def make_alert_dataframe(alert_report):
    alerts = (
        alert_report.get("alerts", [])
        if isinstance(alert_report, dict)
        else []
    )

    return pd.DataFrame(alerts)


def make_review_dataframe(alert_report):
    reviews = (
        alert_report.get("review_items", [])
        if isinstance(alert_report, dict)
        else []
    )

    df = pd.DataFrame(reviews)

    if not df.empty and "review_required_for" in df.columns:
        df["Review Required For"] = df["review_required_for"].apply(
            lambda values: (
                ", ".join(values)
                if isinstance(values, list)
                else str(values)
            )
        )

    return df


def save_json_report(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False,
            default=str
        )


# =========================================================
# 5. LOAD DATA AND REPORTS
# =========================================================
st.markdown("""
<div class="hero">
  <div class="hero-tape"></div>
  <div class="hero-body">
    <div class="main-title">🦺 BuildSure AI</div>
    <div class="subtitle">
      Agentic Construction Risk Intelligence Platform<br>
      AI-Powered Construction Risk, Worker Safety &amp; Compliance Agent Network
    </div>
  </div>
</div>
""", unsafe_allow_html=True)


if not DATA_PATH.exists():
    st.error(f"Site monitoring CSV not found: {DATA_PATH}")
    st.stop()


site_df = load_site_data(str(DATA_PATH))
site_summary = make_site_assessments(site_df)

worker_file_data = load_json_if_available(WORKER_REPORT_PATH)
alert_file_data = load_json_if_available(ALERT_REPORT_PATH)

workers = (
    worker_file_data
    if isinstance(worker_file_data, list)
    else SAMPLE_WORKERS
)

alert_report = (
    alert_file_data
    if isinstance(alert_file_data, dict)
    else SAMPLE_ALERT_REPORT
)

if isinstance(worker_file_data, list) and isinstance(alert_file_data, dict):
    report_source = "Generated JSON report files"
else:
    report_source = "Demonstration snapshot (no generated report file found)"


worker_df = make_worker_dataframe(workers)
alert_df = make_alert_dataframe(alert_report)
review_df = make_review_dataframe(alert_report)

total_workers = len(worker_df)

unsafe_workers = int(
    (
        worker_df.get(
            "status",
            pd.Series(dtype=str)
        ) == "UNSAFE"
    ).sum()
)

review_workers = int(
    (
        worker_df.get(
            "status",
            pd.Series(dtype=str)
        ) == "NEEDS REVIEW"
    ).sum()
)

safe_workers = max(
    total_workers - unsafe_workers - review_workers,
    0
)

severity_counts = (
    alert_df["severity"].astype(str).str.upper().value_counts()
    if not alert_df.empty and "severity" in alert_df.columns
    else pd.Series(dtype=int)
)

critical_count = int(severity_counts.get("CRITICAL", 0))
high_count = int(severity_counts.get("HIGH", 0))
medium_count = int(severity_counts.get("MEDIUM", 0))
low_count = int(severity_counts.get("LOW", 0))


# =========================================================
# 6. SIDEBAR
# =========================================================
st.sidebar.title("🦺 Site Monitoring")
st.sidebar.markdown("---")

site_names = site_df["site_name"].astype(str).tolist()

selected_site_name = st.sidebar.selectbox(
    "Select construction site",
    site_names
)

selected_row = site_df[
    site_df["site_name"].astype(str) == selected_site_name
].iloc[0]

st.sidebar.markdown("---")
st.sidebar.markdown("### System Status")
st.sidebar.success("Dashboard operational")

st.sidebar.caption(
    "Environmental readings are sample CSV data, not live IoT measurements."
)

st.sidebar.caption(
    f"Safety report source: {report_source}"
)

if st.sidebar.button("↻ Refresh dashboard data"):
    st.cache_data.clear()
    st.rerun()


# =========================================================
# 7. NAVIGATION
# =========================================================
(
    overview_tab,
    image_tab,
    agent_tab,
    worker_tab,
    alert_tab,
    data_tab,
    compliance_tab,
    executive_tab,
) = st.tabs([
    "Site Overview",
    "Image Hazard Detection",
    "Site Risk Agent",
    "Worker Safety",
    "Safety Alerts",
    "Monitoring Data",
    "Compliance & Insurance",
    "Executive Dashboard",
])


# =========================================================
# 8. SITE OVERVIEW — MILESTONE 1
# =========================================================
with overview_tab:
    st.markdown(
        '<div class="section-title">Site Monitoring Overview</div>',
        unsafe_allow_html=True
    )

    total_sites = len(site_df)
    site_workers = int(site_df["workers_present"].sum())

    high_risk_sites = int(
        site_summary["Risk Level"].isin(["High", "Critical"]).sum()
    )

    avg_score = round(
        float(site_summary["Risk Score"].mean()),
        1
    )

    total_hazards = int(site_summary["Hazards"].sum())

    cols = st.columns(5)

    values = [
        ("Sites Monitored", total_sites, "metric-blue"),
        ("Workers Present", site_workers, "metric-grey"),
        ("Hazard Signals", total_hazards, "metric-orange"),
        ("High / Critical Sites", high_risk_sites, "metric-red"),
        ("Average Risk Score", f"{avg_score}/100", "metric-orange"),
    ]

    for col, (label, value, style) in zip(cols, values):
        with col:
            metric_card(label, value, style)

    st.markdown("---")
    show_site_features()

    st.markdown(
        '<div class="section-title">Site Risk Summary</div>',
        unsafe_allow_html=True
    )

    st.dataframe(
        site_summary,
        use_container_width=True,
        hide_index=True
    )

    left, right = st.columns(2)

    with left:
        chart = px.bar(
            site_summary,
            x="Site",
            y="Risk Score",
            color="Risk Level",
            title="Site-wise Environmental Risk Score",
            range_y=[0, 100],
            text="Risk Score",
            color_discrete_map=RISK_COLORS,
        )

        chart.update_traces(
            textposition="outside",
            cliponaxis=False
        )

        chart.update_layout(
            paper_bgcolor=PANEL,
            plot_bgcolor=PANEL,
            font=dict(color=TEXT),
            margin=dict(l=15, r=15, t=65, b=45),
            xaxis=dict(
                title="Construction site",
                gridcolor=LINE
            ),
            yaxis=dict(
                title="Risk score",
                range=[0, 100],
                gridcolor=LINE
            ),
        )

        st.plotly_chart(
            chart,
            use_container_width=True
        )

    with right:
        st.markdown(
            '<div class="section-title">Risk Distribution by Level</div>',
            unsafe_allow_html=True
        )

        order = ["Low", "Medium", "High", "Critical"]

        counts = (
            site_summary["Risk Level"]
            .value_counts()
            .reindex(order, fill_value=0)
            .rename_axis("Risk Level")
            .reset_index(name="Sites")
        )

        counts["Percentage"] = (
            counts["Sites"] /
            max(counts["Sites"].sum(), 1) * 100
        )

        fig = px.bar(
            counts,
            x="Sites",
            y="Risk Level",
            orientation="h",
            color="Risk Level",
            color_discrete_map=RISK_COLORS,
            category_orders={"Risk Level": order},
            text="Percentage",
        )

        fig.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="outside",
            cliponaxis=False
        )

        fig.update_layout(
            height=330,
            showlegend=False,
            paper_bgcolor=PANEL,
            plot_bgcolor=PANEL,
            font=dict(color=TEXT),
            margin=dict(l=15, r=55, t=20, b=40),
            xaxis=dict(
                title="Number of sites",
                gridcolor=LINE
            ),
            yaxis_title="",
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.markdown("---")

    st.markdown(
        '<div class="section-title">Selected Site Environmental Readings</div>',
        unsafe_allow_html=True
    )

    st.write(
        f"**{selected_row['site_name']} — {selected_row['location']}**"
    )

    reading_columns = {
        "temperature_c": "Temperature (°C)",
        "wind_speed_kmh": "Wind Speed (km/h)",
        "dust_level_ug_m3": "Dust Level (µg/m³)",
        "noise_db": "Noise (dB)",
        "rainfall_mm": "Rainfall (mm)",
    }

    readings = pd.DataFrame([
        {"Measurement": label, "Value": selected_row[key]}
        for key, label in reading_columns.items()
        if key in site_df.columns
    ])

    st.dataframe(
        readings,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    show_correlation_heatmap(
        site_df,
        site_summary
    )

    st.info(
        "Prototype note: environmental readings are sample CSV data, "
        "not live IoT sensor measurements."
    )



# =========================================================
# 9. IMAGE HAZARD DETECTION + MILESTONES 1, 2 AND 3
# =========================================================
with image_tab:
    st.markdown(
        '<div class="section-title">Construction Site Image Hazard Detection</div>',
        unsafe_allow_html=True
    )
    st.write(
        "Upload an image to run construction hazard detection, "
        "worker safety monitoring, compliance validation and insurance assessment."
    )

    uploaded_file = st.file_uploader(
        "Choose a construction-site image",
        type=["jpg", "jpeg", "png"],
        key="site_image_upload"
    )

    if not MODEL_PATH.exists():
        st.error(f"Trained site-risk model weights not found: {MODEL_PATH}")
        st.caption("Check the MODEL_PATH setting near the top of app.py.")

    elif uploaded_file is not None:
        image = Image.open(uploaded_file).convert("RGB")

        st.image(
            image,
            caption="Uploaded construction-site image",
            use_container_width=True
        )

        if st.button("Run Hazard Detection", type="primary"):
            temp_image_path = None

            try:
                with st.spinner(
                    "Running Milestones 1, 2 and 3. Please wait..."
                ):
                    # -------------------------------------------------
                    # STEP 1: LOAD YOLO MODEL AND RUN INFERENCE ONCE
                    # -------------------------------------------------
                    model = load_model(str(MODEL_PATH))

                    prediction = model.predict(
                        source=image,
                        imgsz=416,
                        conf=0.40,
                        device="cpu",
                        verbose=False
                    )[0]

                    annotated_rgb = prediction.plot()[:, :, ::-1]

                    counts = Counter()
                    detection_rows = []

                    if prediction.boxes is not None:
                        for box in prediction.boxes:
                            class_id = int(box.cls[0])
                            class_name = model.names[class_id]
                            confidence = float(box.conf[0])

                            counts[class_name] += 1

                            detection_rows.append({
                                "Detected Class": class_name,
                                "Confidence": round(confidence, 3)
                            })

                    # -------------------------------------------------
                    # STEP 2: MILESTONE 1 - SITE RISK AGENT
                    # -------------------------------------------------
                    assessment = agent.assess(
                        selected_row.to_dict(),
                        dict(counts)
                    )

                    st.session_state["last_site_analysis"] = {
                        "annotated": annotated_rgb,
                        "detections": detection_rows,
                        "counts": dict(counts),
                        "assessment": assessment,
                        "image_name": uploaded_file.name,
                        "site_name": selected_site_name
                    }

                    # -------------------------------------------------
                    # STEP 3: SAVE TEMPORARY IMAGE
                    # -------------------------------------------------
                    suffix = Path(uploaded_file.name).suffix or ".jpg"

                    with tempfile.NamedTemporaryFile(
                        suffix=suffix,
                        delete=False
                    ) as temp_file:
                        temp_file.write(uploaded_file.getvalue())
                        temp_image_path = Path(temp_file.name)

                    # -------------------------------------------------
                    # STEP 4: MILESTONE 2 - WORKER PPE MONITORING
                    # -------------------------------------------------
                    new_workers = monitor_workers(
                        temp_image_path,
                        prediction=prediction,
                        model_instance=model
                    )

                    if not isinstance(new_workers, list):
                        raise RuntimeError(
                            "Worker monitoring did not return a valid list."
                        )

                    # Save the actual worker report.
                    with WORKER_REPORT_PATH.open(
                        "w", encoding="utf-8"
                    ) as file:
                        json.dump(
                            new_workers,
                            file,
                            indent=4,
                            ensure_ascii=False
                        )

                    # -------------------------------------------------
                    # STEP 5: MILESTONE 2 - SAFETY ALERTS
                    # -------------------------------------------------
                    new_alert_report = generate_safety_alerts(new_workers)

                    if not isinstance(new_alert_report, dict):
                        raise RuntimeError(
                            "Safety alert generation returned an invalid report."
                        )

                    with ALERT_REPORT_PATH.open(
                        "w", encoding="utf-8"
                    ) as file:
                        json.dump(
                            new_alert_report,
                            file,
                            indent=4,
                            ensure_ascii=False
                        )

                    # -------------------------------------------------
                    # STEP 6: MILESTONE 3 - COMPLIANCE, REGULATORY
                    # VALIDATION AND INSURANCE ASSESSMENT
                    # -------------------------------------------------
                    milestone3_result = None
                    milestone3_error = None

                    try:
                        milestone3 = Milestone3Workflow()

                        milestone3_result = milestone3.execute_from_workers(
                            workers=new_workers,
                            site_name=selected_site_name,
                            site_risk_score=assessment.get("score"),
                            source_metadata={
                                "image_name": uploaded_file.name,
                                "site_name": selected_site_name,
                                "worker_count": len(new_workers),
                                "source_module": (
                                    "Milestone 2 - Worker Safety Analysis"
                                )
                            }
                        )

                        st.session_state["milestone3_result"] = (
                            milestone3_result
                        )

                        st.session_state.pop(
                            "milestone3_error", None
                        )

                    except Exception as error:
                        milestone3_error = str(error)

                        st.session_state["milestone3_error"] = (
                            milestone3_error
                        )

                    # -------------------------------------------------
                    # STEP 7: SAVE LATEST RESULTS IN SESSION STATE
                    # -------------------------------------------------
                    st.session_state["worker_safety_report"] = new_workers
                    st.session_state["safety_alert_report"] = new_alert_report

                    st.session_state["last_worker_analysis"] = {
                        "image_name": uploaded_file.name,
                        "site_name": selected_site_name,
                        "worker_count": len(new_workers),
                        "alert_count": len(
                            new_alert_report.get("alerts", [])
                        ),
                        "review_count": len(
                            new_alert_report.get("review_items", [])
                        ),
                        "generated_at": new_alert_report.get("generated_at"),
                        "milestone3_completed": (
                            milestone3_result is not None
                        )
                    }

                # -------------------------------------------------
                # STEP 8: DISPLAY RESULTS
                # -------------------------------------------------
                st.success(
                    "Milestone 1 and Milestone 2 completed successfully."
                )

                st.write(
                    f"**Workers monitored:** {len(new_workers)}"
                )
                st.write(
                    f"**Safety alerts:** "
                    f"{len(new_alert_report.get('alerts', []))}"
                )
                st.write(
                    f"**Workers requiring review:** "
                    f"{len(new_alert_report.get('review_items', []))}"
                )

                if milestone3_result is not None:
                    st.success(
                        "Milestone 3 completed successfully. "
                        "Compliance, regulatory and insurance reports "
                        "have been generated."
                    )
                else:
                    st.error(
                        "Milestone 3 could not be completed. "
                        "Milestone 1 and 2 results have still been saved."
                    )
                    st.code(
                        milestone3_error or "Unknown Milestone 3 error"
                    )

                # Refresh dashboard data and show the newest report.
                st.rerun()

            except Exception as exc:
                st.error(
                    f"Image or worker safety analysis failed: {exc}"
                )
                st.exception(exc)

            finally:
                if (
                    temp_image_path is not None
                    and temp_image_path.exists()
                ):
                    try:
                        temp_image_path.unlink()
                    except OSError:
                        pass

        # -------------------------------------------------
        # DISPLAY LATEST IMAGE ANALYSIS
        # -------------------------------------------------
        result = st.session_state.get("last_site_analysis")

        if (
            result
            and result["image_name"] == uploaded_file.name
            and result["site_name"] == selected_site_name
        ):
            st.markdown("---")
            st.markdown(
                '<div class="section-title">Detection Output</div>',
                unsafe_allow_html=True
            )

            st.image(
                result["annotated"],
                caption="YOLOv8 Annotated Prediction",
                use_container_width=True
            )

            if result["detections"]:
                st.dataframe(
                    pd.DataFrame(result["detections"]),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.warning(
                    "No objects detected above the confidence threshold."
                )

            assessment = result["assessment"]

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Risk Score",
                f"{assessment['score']}/100"
            )

            col2.metric(
                "Risk Level",
                assessment["risk_level"]
            )

            ppe_count = sum(
                result["counts"].get(key, 0)
                for key in getattr(agent, "PPE_WEIGHTS", {})
            )

            col3.metric(
                "Detected PPE Signals",
                ppe_count
            )

            if assessment.get("context_signals"):
                st.markdown(
                    '<div class="section-title">Equipment and Traffic Context</div>',
                    unsafe_allow_html=True
                )

                for signal in assessment["context_signals"]:
                    st.write("• " + signal)

            st.markdown(
                '<div class="section-title">Site Risk Agent Recommendations</div>',
                unsafe_allow_html=True
            )

            for recommendation in assessment.get(
                "recommendations", []
            ):
                st.write("• " + recommendation)

            report = pd.DataFrame([{
                "Image": result["image_name"],
                "Site": result["site_name"],
                "Detected Classes": "; ".join(
                    f"{key}: {value}"
                    for key, value in result["counts"].items()
                ),
                "Risk Score": assessment["score"],
                "Risk Level": assessment["risk_level"],
                "Recommendations": " | ".join(
                    assessment.get("recommendations", [])
                )
            }])

            st.download_button(
                "Download Image Assessment CSV",
                report.to_csv(index=False).encode("utf-8"),
                "image_risk_assessment.csv",
                "text/csv"
            )

            st.warning(
                "Image-level detections do not reliably associate each "
                "PPE item with a specific worker. Human verification "
                "is required."
            )

# =========================================================
# 10. SITE RISK AGENT — MILESTONE 1
# =========================================================
with agent_tab:

    st.markdown(
        '<div class="section-title">'
        'Site Risk Agent — Observe → Analyse → Decide → Act'
        '</div>',
        unsafe_allow_html=True
    )

    st.write(f"**Selected Site:** {selected_site_name}")

    image_result = st.session_state.get(
        "last_site_analysis"
    )

    if (
        image_result
        and image_result["site_name"] == selected_site_name
    ):

        assessment = image_result["assessment"]

        st.success(
            f"Analysing uploaded image: {image_result['image_name']}"
        )

        st.caption(
            "Assessment includes YOLO image detections "
            "and environmental readings."
        )

    else:

        assessment = agent.assess(
            selected_row.to_dict()
        )

        st.info(
            "No image analysis available for this site. "
            "Showing environmental sample-data assessment."
        )

    a, b = st.columns(2)

    a.metric(
        "Risk Score",
        f"{assessment['score']}/100"
    )

    b.metric(
        "Risk Level",
        assessment["risk_level"]
    )

    st.markdown(
        '<div class="section-title">Agent Decision Process</div>',
        unsafe_allow_html=True
    )

    for stage, explanation in assessment["trace"].items():

        with st.expander(stage, expanded=True):
            st.write(explanation)

    st.markdown(
        '<div class="section-title">Detected Hazard Signals</div>',
        unsafe_allow_html=True
    )

    if assessment["hazards"]:

        for hazard in assessment["hazards"]:
            st.write("⚠️ " + hazard)

    else:

        st.success(
            "No configured hazard threshold was triggered."
        )

    st.markdown(
        '<div class="section-title">Recommended Actions</div>',
        unsafe_allow_html=True
    )

    for recommendation in assessment["recommendations"]:
        st.write("• " + recommendation)

    st.caption(
        "Explainable rule-based agent prototype. "
        "Image-level PPE signals require human verification."
    )


# =========================================================
# 11. WORKER SAFETY & PPE DASHBOARD — MILESTONE 2
# =========================================================
with worker_tab:

    st.markdown(
        '<div class="section-title">Worker Safety & PPE Compliance</div>',
        unsafe_allow_html=True
    )

    st.caption(
        f"Data source: {report_source}"
    )

    latest_worker_run = st.session_state.get(
        "last_worker_analysis"
    )

    if latest_worker_run:

        st.caption(
            f"Latest analysed image: {latest_worker_run['image_name']} | "
            f"Site: {latest_worker_run['site_name']}"
        )

    if worker_df.empty:

        st.warning(
            "No worker records are available."
        )

    else:

        k1, k2, k3, k4 = st.columns(4)

        k1.metric(
            "Workers Monitored",
            total_workers
        )

        k2.metric(
            "Unsafe Workers",
            unsafe_workers
        )

        k3.metric(
            "Needs Review",
            review_workers
        )

        k4.metric(
            "No Flagged Status",
            safe_workers
        )

        st.markdown("---")

        st.markdown(
            '<div class="section-title">Worker PPE Status</div>',
            unsafe_allow_html=True
        )

        display_cols = [
            c for c in [
                "worker_id",
                "helmet",
                "safety_vest",
                "mask",
                "Confirmed Violations",
                "status"
            ]
            if c in worker_df.columns
        ]

        display_df = worker_df[display_cols].rename(
            columns={
                "worker_id": "Worker ID",
                "helmet": "Hardhat",
                "safety_vest": "Safety Vest",
                "mask": "Mask",
                "status": "Overall Status",
            }
        )

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

        left, right = st.columns(2)

        with left:

            if "status" in worker_df.columns:

                status_counts = (
                    worker_df["status"]
                    .value_counts()
                    .rename_axis("Status")
                    .reset_index(name="Workers")
                )

                fig = px.pie(
                    status_counts,
                    names="Status",
                    values="Workers",
                    hole=0.55,
                    title="Worker Safety Status"
                )

                fig.update_layout(
                    paper_bgcolor=PANEL,
                    plot_bgcolor=PANEL,
                    font=dict(color=TEXT)
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        with right:

            ppe_rows = []

            for field, label in [
                ("helmet", "Hardhat"),
                ("safety_vest", "Safety Vest"),
                ("mask", "Mask")
            ]:

                if field in worker_df.columns:

                    values = (
                        worker_df[field]
                        .astype(str)
                        .str.lower()
                    )

                    ppe_rows.extend([
                        {
                            "PPE Item": label,
                            "Result": "Detected",
                            "Workers": int(
                                values.eq("ppe detected").sum()
                            )
                        },
                        {
                            "PPE Item": label,
                            "Result": "Violation",
                            "Workers": int(
                                values.eq("violation detected").sum()
                            )
                        },
                        {
                            "PPE Item": label,
                            "Result": "Unknown",
                            "Workers": int(
                                values.eq("unknown").sum()
                            )
                        },
                    ])

            ppe_df = pd.DataFrame(ppe_rows)

            if not ppe_df.empty:

                fig = px.bar(
                    ppe_df,
                    x="PPE Item",
                    y="Workers",
                    color="Result",
                    barmode="group",
                    title="PPE Detection Breakdown",
                    color_discrete_map={
                        "Detected": "#3fb27f",
                        "Violation": "#d6384a",
                        "Unknown": "#e0c341"
                    }
                )

                fig.update_layout(
                    paper_bgcolor=PANEL,
                    plot_bgcolor=PANEL,
                    font=dict(color=TEXT),
                    xaxis=dict(gridcolor=LINE),
                    yaxis=dict(gridcolor=LINE)
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        st.markdown(
            '<div class="section-title">Worker-level Details</div>',
            unsafe_allow_html=True
        )

        if "worker_id" in worker_df.columns:

            selected_worker = st.selectbox(
                "Inspect worker",
                worker_df["worker_id"].tolist(),
                key="worker_detail_select"
            )

            worker_record = worker_df[
                worker_df["worker_id"] == selected_worker
            ].iloc[0]

            st.write(
                f"**Worker {selected_worker} — "
                f"{worker_record.get('status', 'UNKNOWN')}**"
            )

            detail_cols = st.columns(3)

            detail_cols[0].metric(
                "Hardhat",
                worker_record.get("helmet", "Not available")
            )

            detail_cols[1].metric(
                "Safety Vest",
                worker_record.get("safety_vest", "Not available")
            )

            detail_cols[2].metric(
                "Mask",
                worker_record.get("mask", "Not available")
            )

            violations = worker_record.get(
                "violations",
                []
            )

            if isinstance(violations, list) and violations:

                st.error(
                    "Confirmed violation(s): " +
                    ", ".join(violations)
                )

            elif worker_record.get("status") == "NEEDS REVIEW":

                st.warning(
                    "At least one PPE result is unknown. "
                    "Send this record for human review; "
                    "do not treat unknown as a confirmed violation."
                )

            else:

                st.success(
                    "No confirmed PPE violation is listed for this worker."
                )

        st.download_button(
            "Download Worker Safety CSV",
            worker_df.to_csv(index=False).encode("utf-8"),
            "worker_safety_report.csv",
            "text/csv"
        )

        st.download_button(
            "Download Worker Safety JSON",
            json.dumps(
                workers,
                indent=4
            ).encode("utf-8"),
            "worker_safety_report.json",
            "application/json"
        )


# =========================================================
# 12. ALERTS & REVIEW QUEUE — MILESTONE 2
# =========================================================
with alert_tab:

    st.markdown(
        '<div class="section-title">Safety Alert Centre</div>',
        unsafe_allow_html=True
    )

    st.caption(
        f"Alert report generated at: "
        f"{alert_report.get('generated_at', 'Timestamp unavailable')}"
    )

    st.caption(
        "Severity policy: Missing Hardhat = CRITICAL; "
        "Missing Safety Vest = HIGH; Missing Mask = MEDIUM. "
        "Unknown PPE is routed to review, not an alert."
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "Total Alerts",
        len(alert_df)
    )

    b.metric(
        "Critical",
        critical_count
    )

    c.metric(
        "High",
        high_count
    )

    d.metric(
        "Medium",
        medium_count
    )

    st.markdown("---")

    st.markdown(
        '<div class="section-title">Confirmed Safety Alerts</div>',
        unsafe_allow_html=True
    )

    if alert_df.empty:

        st.success(
            "No confirmed safety alerts in this report."
        )

    else:

        severity_filter = st.multiselect(
            "Filter by severity",
            ["CRITICAL", "HIGH", "MEDIUM", "LOW"],
            default=sorted(
                alert_df["severity"]
                .astype(str)
                .str.upper()
                .unique()
                .tolist()
            ),
        )

        filtered_alerts = alert_df[
            alert_df["severity"]
            .astype(str)
            .str.upper()
            .isin(severity_filter)
        ]

        st.dataframe(
            filtered_alerts,
            use_container_width=True,
            hide_index=True
        )

        if "severity" in alert_df.columns:

            sev_chart = (
                alert_df["severity"]
                .astype(str)
                .str.upper()
                .value_counts()
                .rename_axis("Severity")
                .reset_index(name="Alerts")
            )

            sev_chart["Severity"] = pd.Categorical(
                sev_chart["Severity"],
                ["CRITICAL", "HIGH", "MEDIUM", "LOW"],
                ordered=True
            )

            sev_chart = sev_chart.sort_values(
                "Severity"
            )

            fig = px.bar(
                sev_chart,
                x="Severity",
                y="Alerts",
                color="Severity",
                color_discrete_map=SEVERITY_COLORS,
                title="Alerts by Severity"
            )

            fig.update_layout(
                showlegend=False,
                paper_bgcolor=PANEL,
                plot_bgcolor=PANEL,
                font=dict(color=TEXT),
                xaxis=dict(gridcolor=LINE),
                yaxis=dict(gridcolor=LINE)
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.download_button(
            "Download Safety Alerts CSV",
            alert_df.to_csv(index=False).encode("utf-8"),
            "safety_alert_report.csv",
            "text/csv"
        )

        st.download_button(
            "Download Safety Alerts JSON",
            json.dumps(
                alert_report,
                indent=4
            ).encode("utf-8"),
            "safety_alert_report.json",
            "application/json"
        )

    st.markdown("---")

    st.markdown(
        '<div class="section-title">Human Review Queue — Unknown PPE</div>',
        unsafe_allow_html=True
    )

    if review_df.empty:

        st.success(
            "No pending review items."
        )

    else:

        review_cols = [
            c for c in [
                "worker_id",
                "Review Required For",
                "status"
            ]
            if c in review_df.columns
        ]

        st.dataframe(
            review_df[review_cols].rename(
                columns={
                    "worker_id": "Worker ID",
                    "status": "Review Status",
                }
            ),
            use_container_width=True,
            hide_index=True
        )

        st.warning(
            f"{len(review_df)} worker review record(s) are present. "
            "Unknown PPE is not counted as a confirmed violation."
        )

        st.download_button(
            "Download Review Queue CSV",
            review_df.to_csv(index=False).encode("utf-8"),
            "ppe_review_queue.csv",
            "text/csv"
        )


# =========================================================
# 13. MONITORING DATA
# =========================================================
with data_tab:

    st.markdown(
        '<div class="section-title">Site Monitoring Dataset</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Environmental and site-monitoring records used by "
        "the Site Risk Intelligence system."
    )

    st.dataframe(
        site_df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Site Monitoring CSV",
        site_df.to_csv(index=False).encode("utf-8"),
        "site_monitoring_sample.csv",
        "text/csv"
    )

    st.caption(
        "Replace sample readings with verified site sensor "
        "or monitoring data before operational use."
    )

    st.markdown("---")

    st.markdown(
        '<div class="section-title">Milestone 2 Report File Status</div>',
        unsafe_allow_html=True
    )

    status_data = pd.DataFrame([
        {
            "Report": "Worker safety report",
            "Expected path": str(
                WORKER_REPORT_PATH.relative_to(BASE_DIR)
            ),
            "File status": (
                "Found"
                if WORKER_REPORT_PATH.exists()
                else "Not found — using demonstration snapshot"
            )
        },
        {
            "Report": "Safety alert report",
            "Expected path": str(
                ALERT_REPORT_PATH.relative_to(BASE_DIR)
            ),
            "File status": (
                "Found"
                if ALERT_REPORT_PATH.exists()
                else "Not found — using demonstration snapshot"
            )
        },
    ])

    st.dataframe(
        status_data,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    st.markdown(
        '<div class="section-title">Milestone 3 Report File Status</div>',
        unsafe_allow_html=True
    )

    milestone3_files = sorted(
        REPORTS_DIR.glob("milestone3_complete_*.json"),
        key=lambda path: path.stat().st_mtime,
        reverse=True
    )

    if milestone3_files:

        st.success(
            f"{len(milestone3_files)} consolidated Milestone 3 report(s) found."
        )

        st.write(
            f"Latest report: `{milestone3_files[0].name}`"
        )

    else:

        st.info(
            "No consolidated Milestone 3 report found yet. "
            "Upload an image and run the complete workflow."
        )


# =========================================================
# 14. COMPLIANCE & INSURANCE — MILESTONE 3
# =========================================================
with compliance_tab:

    st.markdown(
        '<div class="section-title">Compliance & Insurance Intelligence</div>',
        unsafe_allow_html=True
    )

    latest_milestone3_error = st.session_state.get(
        "milestone3_error"
    )

    if latest_milestone3_error:

        st.warning(
            "The latest Milestone 3 execution encountered an error. "
            "Previously generated reports, if available, can still be viewed."
        )

        with st.expander("View latest Milestone 3 error"):
            st.code(
                latest_milestone3_error
            )

    render_milestone3_dashboard(
        reports_dir=REPORTS_DIR,
        panel=PANEL,
        text_color=TEXT,
        line_color=LINE,
    )

# =========================================================
# 15. EXECUTIVE DASHBOARD — MILESTONE 4
# =========================================================
with executive_tab:

    render_milestone4_dashboard(
        reports_dir=REPORTS_DIR,
        panel=PANEL,
        text_color=TEXT,
        line_color=LINE,
    )
# =========================================================
# 16. FOOTER
# =========================================================
st.divider()

st.caption(
    "BuildSure AI | Milestone 1: Site Risk Intelligence | "
    "Milestone 2: Safety Intelligence & Worker Protection | "
    "Milestone 3: Compliance & Insurance Intelligence"
)

st.caption(
    "Demonstration prototype only. PPE detections, compliance "
    "assessments and insurance indicators require human verification."
)
