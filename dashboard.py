
from pathlib import Path
from datetime import datetime
from collections import Counter

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from PIL import Image
from ultralytics import YOLO


# =====================================================
# CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="BuildSure AI",
    page_icon="🏗️",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = (
    BASE_DIR
    / "data/raw/results_yolov8n_100e/kaggle/working/"
      "runs/detect/train/weights/best.pt"
)

# Provisional risk rules. These are not independently
# validated construction-safety probabilities.
RISK_RULES = {
    "NO-Hardhat": {
        "type": "PPE Compliance",
        "probability": 4,
        "impact": 4
    },
    "NO-Safety Vest": {
        "type": "PPE Compliance",
        "probability": 4,
        "impact": 3
    },
    "NO-Mask": {
        "type": "Respiratory Protection",
        "probability": 3,
        "impact": 3
    },
    "machinery": {
        "type": "Equipment Safety",
        "probability": 2,
        "impact": 4
    },
    "vehicle": {
        "type": "Traffic Safety",
        "probability": 2,
        "impact": 4
    }
}


# =====================================================
# CYBER BLUE THEME
# =====================================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #050B18, #0B1428);
    color: #EAF4FF;
}
[data-testid="stSidebar"] {
    background: #081426;
    border-right: 1px solid #1767A5;
}
h1,h2,h3 {
    color: #EAF4FF !important;
}
.metric-card {
    background: linear-gradient(145deg,#102844,#0A192D);
    border: 1px solid #1767A5;
    border-radius: 13px;
    padding: 18px;
    min-height: 115px;
}
.metric-label {
    color: #AFCBE4;
    font-size: 12px;
}
.metric-value {
    color: #35B9FF;
    font-size: 30px;
    font-weight: 750;
    margin-top: 9px;
}
.section-card {
    background: #0D1D32;
    border: 1px solid #173D61;
    border-radius: 13px;
    padding: 17px;
}
.neon {
    color: #35B9FF;
    font-weight: 700;
    letter-spacing: 2px;
}
div.stButton > button {
    background: linear-gradient(90deg,#0877C9,#00A6FF);
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 700;
    min-height: 43px;
}
hr {
    border-color: #173D61;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# SESSION STATE
# =====================================================

if "history" not in st.session_state:
    st.session_state.history = []

if "latest" not in st.session_state:
    st.session_state.latest = None


# =====================================================
# MODEL
# =====================================================

@st.cache_resource
def load_model(path):
    return YOLO(str(path))


model = None
model_error = None

if MODEL_PATH.exists():
    try:
        model = load_model(str(MODEL_PATH))
    except Exception as exc:
        model_error = str(exc)


# =====================================================
# RISK HELPERS
# =====================================================

def risk_level(score):
    if score >= 17:
        return "Critical"
    if score >= 10:
        return "High"
    if score >= 5:
        return "Moderate"
    return "Low"


def evaluate_detections(detections):
    risks = []

    for detection in detections:
        name = detection["class"]

        if name in RISK_RULES:
            rule = RISK_RULES[name]
            score = rule["probability"] * rule["impact"]

            risks.append({
                "Hazard": name,
                "Risk Type": rule["type"],
                "Probability": rule["probability"],
                "Impact": rule["impact"],
                "Risk Score": score,
                "Risk Level": risk_level(score),
                "Confidence": detection["confidence"]
            })

    return risks


def site_risk_score(risks):
    if not risks:
        return 0

    # Provisional aggregate: maximum identified risk
    # normalised to a 100-point scale.
    return round(max(r["Risk Score"] for r in risks) * 4, 1)


def metric_card(label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def make_heatmap(risks):
    matrix = [[0 for _ in range(5)] for _ in range(5)]

    for risk in risks:
        p = risk["Probability"] - 1
        i = risk["Impact"] - 1
        matrix[p][i] += 1

    fig = go.Figure(
        data=go.Heatmap(
            z=matrix,
            x=[1, 2, 3, 4, 5],
            y=[1, 2, 3, 4, 5],
            colorscale=[
                [0.00, "#00C853"],
                [0.25, "#FFD600"],
                [0.50, "#FF9100"],
                [1.00, "#FF1744"]
            ],
            showscale=True,
            colorbar=dict(title="Risk count"),
            text=matrix,
            texttemplate="%{text}"
        )
    )

    fig.update_layout(
        title="Probability × Impact Risk Matrix",
        xaxis_title="Impact",
        yaxis_title="Probability",
        template="plotly_dark",
        paper_bgcolor="#0D1D32",
        plot_bgcolor="#0D1D32",
        font_color="white"
    )

    return fig


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:
    st.markdown("## 🏗️ BuildSure AI")
    st.caption("AGENTIC CONSTRUCTION RISK INTELLIGENCE PLATFORM")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Overview",
            "AI Detection",
            "Risk Analytics",
            "Reports"
        ]
    )

    st.divider()

    if model:
        st.success("AI detection engine ready")
    elif model_error:
        st.error("Model loading failed")
    else:
        st.error("Model checkpoint not found")


# =====================================================
# HEADER
# =====================================================

st.markdown(
    '<p class="neon">BUILDSURE AI</p>',
    unsafe_allow_html=True
)
st.title("BuildSure AI")
st.caption("Agentic Construction Risk Intelligence Platform")
st.divider()


# =====================================================
# CURRENT DATA
# =====================================================

latest = st.session_state.latest

if latest:
    record = latest["record"]
    risks = record["risks"]
else:
    record = None
    risks = []


# =====================================================
# OVERVIEW
# =====================================================

if page == "Overview":

    st.subheader("Key Performance Indicators")

    active = len(risks)
    hazards = len(risks)
    high_zones = sum(
        r["Risk Level"] in ["High", "Critical"]
        for r in risks
    )
    score = site_risk_score(risks)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("ACTIVE RISKS", active)
    with c2:
        metric_card("HAZARDS DETECTED", hazards)
    with c3:
        metric_card("HIGH-RISK INDICATORS", high_zones)
    with c4:
        metric_card("SITE RISK SCORE", f"{score}/100")

    st.caption(
        "High-risk indicators are not confirmed physical zones. "
        "Zone identification requires site-location data."
    )

    st.markdown("### Site Risk Features")

    features = [
        ("AI Hazard Detection", "YOLOv8 visual object detection"),
        ("PPE Compliance", "Helmet, vest and mask indicators"),
        ("Equipment Monitoring", "Machinery and vehicle detection"),
        ("Risk Assessment", "Rule-based probability and impact"),
        ("Risk Analytics", "Heatmap and category distribution"),
        ("Safety Reporting", "Downloadable analysis reports")
    ]

    cols = st.columns(3)

    for index, (title, description) in enumerate(features):
        with cols[index % 3]:
            st.markdown(
                f"""
                <div class="section-card">
                    <h4>{title}</h4>
                    <p>{description}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("### Latest Site Analysis")

    if record:
        st.write("Image:", record["image"])
        st.write("Analysis time:", record["time"])
        st.write("Risk assessment:", record["overall"])
    else:
        st.info("Upload and analyse an image to populate the dashboard.")


# =====================================================
# AI DETECTION
# =====================================================

elif page == "AI Detection":

    st.subheader("Construction Site AI Detection")

    if not model:
        st.error(
            "YOLOv8 model unavailable. Check the checkpoint path "
            "and model loading error."
        )
        if model_error:
            st.code(model_error)

    else:
        uploaded = st.file_uploader(
            "Upload one construction-site image",
            type=["jpg", "jpeg", "png"]
        )

        confidence = st.slider(
            "Detection confidence",
            0.10, 0.95, 0.35, 0.05
        )

        if uploaded:
            image = Image.open(uploaded).convert("RGB")

            st.image(
                image,
                caption="Uploaded site image",
                use_container_width=True
            )

            if st.button("RUN AI ANALYSIS", use_container_width=True):

                with st.spinner("Analysing construction site..."):

                    try:
                        result = model.predict(
                            source=image,
                            conf=confidence,
                            verbose=False
                        )[0]

                        detections = []

                        if result.boxes is not None:
                            for box in result.boxes:
                                class_id = int(box.cls.item())
                                class_name = result.names[class_id]

                                detections.append({
                                    "class": class_name,
                                    "confidence": round(
                                        float(box.conf.item()), 4
                                    )
                                })

                        risks = evaluate_detections(detections)

                        if risks:
                            maximum = max(
                                r["Risk Score"] for r in risks
                            )
                            overall = risk_level(maximum)
                        else:
                            overall = "No mapped risk detected"

                        annotated = result.plot()[:, :, ::-1]

                        record = {
                            "time": datetime.now().strftime(
                                "%Y-%m-%d %H:%M:%S"
                            ),
                            "image": uploaded.name,
                            "detections": detections,
                            "risks": risks,
                            "overall": overall,
                            "score": site_risk_score(risks)
                        }

                        st.session_state.latest = {
                            "record": record,
                            "annotated": annotated
                        }

                        st.session_state.history.append(record)

                    except Exception as exc:
                        st.error(f"Analysis failed: {exc}")

        latest = st.session_state.latest

        if latest:
            record = latest["record"]

            st.divider()
            st.subheader("AI Detection Results")

            left, right = st.columns([1.5, 1])

            with left:
                st.image(
                    latest["annotated"],
                    caption="YOLOv8 detection output",
                    use_container_width=True
                )

            with right:
                metric_card(
                    "OBJECTS DETECTED",
                    len(record["detections"])
                )

                metric_card(
                    "RISK SCORE",
                    f'{record["score"]}/100'
                )

                st.markdown("### Overall Risk")

                if record["overall"] == "Critical":
                    st.error("Critical risk indicator")
                elif record["overall"] == "High":
                    st.error("High risk indicator")
                elif record["overall"] == "Moderate":
                    st.warning("Moderate risk indicator")
                else:
                    st.info(record["overall"])

            st.markdown("### Detected Objects")

            if record["detections"]:
                st.dataframe(
                    pd.DataFrame(record["detections"]),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No objects detected.")

            st.markdown("### Identified Risk Indicators")

            if record["risks"]:
                st.dataframe(
                    pd.DataFrame(record["risks"]),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info(
                    "No mapped risk indicators. This does not prove "
                    "that the construction site is safe."
                )


# =====================================================
# RISK ANALYTICS
# =====================================================

elif page == "Risk Analytics":

    st.subheader("Risk Intelligence & Analytics")

    if not st.session_state.history:
        st.info("Analyse an image first to generate risk analytics.")

    else:
        all_risks = [
            risk
            for item in st.session_state.history
            for risk in item["risks"]
        ]

        if all_risks:

            risk_df = pd.DataFrame(all_risks)

            left, right = st.columns(2)

            with left:
                st.plotly_chart(
                    make_heatmap(all_risks),
                    use_container_width=True
                )

            with right:
                distribution = (
                    risk_df.groupby("Risk Type")
                    .size()
                    .reset_index(name="Count")
                )

                fig = px.pie(
                    distribution,
                    names="Risk Type",
                    values="Count",
                    hole=0.55,
                    title="Risk Distribution by Type",
                    template="plotly_dark"
                )

                fig.update_layout(
                    paper_bgcolor="#0D1D32",
                    font_color="white"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            st.markdown("### Risk Distribution Details")

            st.dataframe(
                distribution,
                use_container_width=True,
                hide_index=True
            )

            st.markdown("### Risk Assessment Records")

            st.dataframe(
                risk_df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "The risk matrix is based on provisional rule-based "
                "probability and impact values, not measured site statistics."
            )

        else:
            st.info(
                "Objects were detected, but no mapped risk categories "
                "were found."
            )


# =====================================================
# REPORTS
# =====================================================

elif page == "Reports":

    st.subheader("Construction Site Reports")

    if not st.session_state.history:
        st.info("No analysis reports available yet.")

    else:
        rows = []

        for item in st.session_state.history:
            rows.append({
                "Analysis Time": item["time"],
                "Image": item["image"],
                "Objects Detected": len(item["detections"]),
                "Risk Indicators": len(item["risks"]),
                "Overall Risk": item["overall"],
                "Risk Score": item["score"]
            })

        report_df = pd.DataFrame(rows)

        st.dataframe(
            report_df,
            use_container_width=True,
            hide_index=True
        )

        csv = report_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "DOWNLOAD SITE REPORT",
            data=csv,
            file_name="construction_risk_report.csv",
            mime="text/csv",
            use_container_width=True
        )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "Construction Risk Intelligence | YOLOv8 | "
    "Rule-based preliminary risk assessment"
)
