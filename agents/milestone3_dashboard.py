
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


def load_latest_milestone3_report(reports_dir):
    """Load the newest consolidated Milestone 3 JSON report."""
    reports_dir = Path(reports_dir)
    files = list(reports_dir.glob("milestone3_complete_*.json"))

    if not files:
        return None, None

    latest_file = max(files, key=lambda path: path.stat().st_mtime)

    try:
        with latest_file.open("r", encoding="utf-8") as file:
            return json.load(file), latest_file
    except (OSError, json.JSONDecodeError) as exc:
        st.error(f"Could not load Milestone 3 report: {exc}")
        return None, latest_file


def render_milestone3_dashboard(reports_dir, panel, text_color, line_color):
    """Render Compliance, Regulatory and Insurance dashboard."""
    st.markdown(
        '<div class="section-title">Compliance & Insurance Intelligence</div>',
        unsafe_allow_html=True,
    )

    report, report_path = load_latest_milestone3_report(reports_dir)

    if report is None:
        st.warning(
            "No consolidated Milestone 3 report was found. "
            "Run the Milestone 3 workflow first."
        )
        st.code("python -m agents.milestone3_workflow", language="powershell")
        return

    compliance = report.get("compliance_assessment", {})
    regulatory = report.get("regulatory_validation", {})
    insurance = report.get("insurance_assessment", {})
    summary = report.get("overall_summary", {})

    site_name = report.get("site_name", "Unknown site")
    generated_at = report.get("generated_at", "Not available")

    st.caption(
        f"Site: {site_name} | Generated: {generated_at} | "
        f"Source: {report_path.name}"
    )

    st.info(
        "This dashboard displays the latest saved Milestone 3 assessment. "
        "It is a separate report from the live image analysis shown in "
        "the Milestone 2 Worker Safety tab."
    )

    # -----------------------------------------------------
    # 1. OVERALL METRICS
    # -----------------------------------------------------
    st.markdown(
        '<div class="section-title">Compliance & Risk Overview</div>',
        unsafe_allow_html=True,
    )

    total_workers = int(compliance.get("total_workers", 0))
    compliant = int(compliance.get("compliant_workers", 0))
    non_compliant = int(compliance.get("non_compliant_workers", 0))
    review = int(compliance.get("workers_needing_review", 0))
    compliance_pct = float(compliance.get("compliance_percentage", 0))
    insurance_score = float(insurance.get("insurance_risk_score", 0))
    insurance_category = insurance.get(
        "insurance_risk_category", "Unavailable"
    )
    regulatory_status = regulatory.get("overall_status", "UNAVAILABLE")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("PPE Compliance", f"{compliance_pct:.2f}%")
    c2.metric("Compliant Workers", compliant)
    c3.metric("Non-Compliant Workers", non_compliant)
    c4.metric("Needs Review", review)

    c5, c6, c7 = st.columns(3)
    c5.metric("Regulatory Status", regulatory_status)
    c6.metric("Insurance Risk Score", f"{insurance_score:.2f}/100")
    c7.metric("Insurance Risk Category", insurance_category)

    st.progress(
        max(0.0, min(compliance_pct / 100.0, 1.0)),
        text=f"Overall PPE compliance: {compliance_pct:.2f}%",
    )

    # -----------------------------------------------------
    # 2. WORKER COMPLIANCE
    # -----------------------------------------------------
    st.markdown("---")
    st.markdown(
        '<div class="section-title">Worker Compliance Assessment</div>',
        unsafe_allow_html=True,
    )

    worker_results = compliance.get("worker_results", [])
    worker_rows = []

    for worker in worker_results:
        ppe = worker.get("ppe_status", {})
        worker_rows.append({
            "Worker ID": worker.get("worker_id"),
            "Hardhat": _ppe_label(ppe.get("hardhat")),
            "Safety Mask": _ppe_label(ppe.get("mask")),
            "Safety Vest": _ppe_label(ppe.get("safety_vest")),
            "Compliance Status": worker.get(
                "compliance_status", "Unknown"
            ),
            "Risk Level": worker.get("risk_level", "Unknown"),
            "Violations": "; ".join(
                item.get("description", "")
                for item in worker.get("violations", [])
            ),
            "Review Required": "; ".join(
                item.get("description", "")
                for item in worker.get("needs_review", [])
            ),
        })

    worker_df = pd.DataFrame(worker_rows)

    if not worker_df.empty:
        st.dataframe(
            worker_df,
            use_container_width=True,
            hide_index=True,
        )

        left, right = st.columns(2)

        with left:
            status_counts = (
                worker_df["Compliance Status"]
                .value_counts()
                .rename_axis("Status")
                .reset_index(name="Workers")
            )

            fig = px.pie(
                status_counts,
                names="Status",
                values="Workers",
                hole=0.55,
                title="Worker Compliance Distribution",
                color="Status",
                color_discrete_map={
                    "Compliant": "#3fb27f",
                    "Non-Compliant": "#d6384a",
                    "Needs Review": "#e0c341",
                },
            )
            fig.update_layout(
                paper_bgcolor=panel,
                plot_bgcolor=panel,
                font=dict(color=text_color),
            )
            st.plotly_chart(fig, use_container_width=True)

        with right:
            ppe_summary = []
            for field, label in [
                ("Hardhat", "Hardhat"),
                ("Safety Mask", "Safety Mask"),
                ("Safety Vest", "Safety Vest"),
            ]:
                values = worker_df[field].value_counts()
                for status in ["Detected", "Missing", "Unverified"]:
                    ppe_summary.append({
                        "PPE Item": label,
                        "Result": status,
                        "Workers": int(values.get(status, 0)),
                    })

            ppe_df = pd.DataFrame(ppe_summary)
            fig = px.bar(
                ppe_df,
                x="PPE Item",
                y="Workers",
                color="Result",
                barmode="group",
                title="PPE Verification Breakdown",
                color_discrete_map={
                    "Detected": "#3fb27f",
                    "Missing": "#d6384a",
                    "Unverified": "#e0c341",
                },
            )
            fig.update_layout(
                paper_bgcolor=panel,
                plot_bgcolor=panel,
                font=dict(color=text_color),
                xaxis=dict(gridcolor=line_color),
                yaxis=dict(gridcolor=line_color),
            )
            st.plotly_chart(fig, use_container_width=True)

        st.download_button(
            "Download Compliance Worker CSV",
            worker_df.to_csv(index=False).encode("utf-8"),
            "milestone3_worker_compliance.csv",
            "text/csv",
            key="m3_worker_csv",
        )

    else:
        st.warning("The compliance report has no worker-level records.")

    # -----------------------------------------------------
    # 3. REGULATORY VALIDATION
    # -----------------------------------------------------
    st.markdown("---")
    st.markdown(
        '<div class="section-title">Regulatory Validation</div>',
        unsafe_allow_html=True,
    )

    rule_results = regulatory.get("rule_results", [])
    rule_rows = []

    for rule in rule_results:
        rule_rows.append({
            "Rule ID": rule.get("rule_id"),
            "Requirement": rule.get("rule_name"),
            "Status": rule.get("status"),
            "Workers Assessed": rule.get("total_workers", 0),
            "Passed": rule.get("passed_count", 0),
            "Failed": rule.get("failed_count", 0),
            "Needs Review": rule.get("review_count", 0),
            "Description": rule.get("description", ""),
        })

    rule_df = pd.DataFrame(rule_rows)

    if not rule_df.empty:
        st.dataframe(
            rule_df,
            use_container_width=True,
            hide_index=True,
        )

        r1, r2, r3, r4 = st.columns(4)
        r1.metric("Rules Assessed", regulatory.get("total_rules", 0))
        r2.metric("Passed", regulatory.get("passed_rules", 0))
        r3.metric("Failed", regulatory.get("failed_rules", 0))
        r4.metric(
            "Needs Review",
            regulatory.get("rules_needing_review", 0),
        )

        st.download_button(
            "Download Regulatory Validation CSV",
            rule_df.to_csv(index=False).encode("utf-8"),
            "milestone3_regulatory_validation.csv",
            "text/csv",
            key="m3_regulatory_csv",
        )

    else:
        st.warning("No regulatory rule results are available.")

    # -----------------------------------------------------
    # 4. INSURANCE INTELLIGENCE
    # -----------------------------------------------------
    st.markdown("---")
    st.markdown(
        '<div class="section-title">Insurance Risk Assessment</div>',
        unsafe_allow_html=True,
    )

    left, right = st.columns([1, 1])

    with left:
        st.metric(
            "Indicative Insurance Risk Score",
            f"{insurance_score:.2f}/100",
        )
        st.metric("Risk Category", insurance_category)

        st.caption(
            "This score is an indicative prototype risk indicator, "
            "not an insurance premium or underwriting decision."
        )

    with right:
        score_fig = px.bar(
            x=["Insurance Risk"],
            y=[insurance_score],
            range_y=[0, 100],
            text=[f"{insurance_score:.2f}"],
            title="Insurance Risk Indicator",
        )
        score_fig.update_traces(
            marker_color="#e0c341",
            textposition="outside",
        )
        score_fig.update_layout(
            paper_bgcolor=panel,
            plot_bgcolor=panel,
            font=dict(color=text_color),
            xaxis_title="",
            yaxis_title="Risk score",
            yaxis=dict(range=[0, 100], gridcolor=line_color),
        )
        st.plotly_chart(score_fig, use_container_width=True)

    factors = insurance.get("risk_factors", [])
    if factors:
        st.markdown("**Identified Risk Factors**")
        factor_df = pd.DataFrame([
            {
                "Risk Factor": item.get("factor"),
                "Affected Workers": item.get("affected_workers", 0),
                "Severity": item.get("severity"),
            }
            for item in factors
        ])
        st.dataframe(
            factor_df,
            use_container_width=True,
            hide_index=True,
        )

    actions = insurance.get("recommended_actions", [])
    st.markdown("**Recommended Corrective Actions**")
    if actions:
        for action in actions:
            st.write(f"• {action}")
    else:
        st.info("No recommendations were included in this report.")

    # -----------------------------------------------------
    # 5. REPORT DOWNLOADS
    # -----------------------------------------------------
    st.markdown("---")
    st.markdown(
        '<div class="section-title">Milestone 3 Reports</div>',
        unsafe_allow_html=True,
    )

    d1, d2 = st.columns(2)

    with d1:
        st.download_button(
            "Download Complete Milestone 3 JSON",
            json.dumps(report, indent=4).encode("utf-8"),
            "milestone3_complete_report.json",
            "application/json",
            key="m3_complete_json",
        )

        st.download_button(
            "Download Compliance Assessment JSON",
            json.dumps(compliance, indent=4).encode("utf-8"),
            "compliance_assessment.json",
            "application/json",
            key="m3_compliance_json",
        )

    with d2:
        st.download_button(
            "Download Regulatory Validation JSON",
            json.dumps(regulatory, indent=4).encode("utf-8"),
            "regulatory_validation.json",
            "application/json",
            key="m3_regulatory_json",
        )

        st.download_button(
            "Download Insurance Assessment JSON",
            json.dumps(insurance, indent=4).encode("utf-8"),
            "insurance_assessment.json",
            "application/json",
            key="m3_insurance_json",
        )

    # -----------------------------------------------------
    # 6. IMPORTANT PROTOTYPE NOTES
    # -----------------------------------------------------
    st.markdown("---")
    st.caption(
        compliance.get(
            "assessment_note",
            "Compliance assessment requires human verification.",
        )
    )
    st.warning(
        regulatory.get(
            "legal_notice",
            "This prototype does not provide statutory legal certification.",
        )
    )
    st.info(
        insurance.get(
            "assessment_note",
            "This is not a professional insurance underwriting assessment.",
        )
    )


def _ppe_label(value):
    if value is True:
        return "Detected"
    if value is False:
        return "Missing"
    return "Unverified"
