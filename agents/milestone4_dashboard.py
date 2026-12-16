
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


def _load_latest_report(reports_dir):
    reports_dir = Path(reports_dir)

    files = sorted(
        reports_dir.glob("milestone4_complete_*.json"),
        key=lambda path: path.stat().st_mtime,
        reverse=True
    )

    if not files:
        return None, None

    latest_file = files[0]

    try:
        with latest_file.open("r", encoding="utf-8") as file:
            return json.load(file), latest_file
    except (json.JSONDecodeError, OSError) as exc:
        st.error(f"Could not read Milestone 4 report: {exc}")
        return None, latest_file


def _resolve_report_path(path, base_dir):
    if not path:
        return None

    file_path = Path(str(path))

    if not file_path.is_absolute():
        file_path = Path(base_dir) / file_path

    return file_path


def _show_download(label, path, mime, filename):
    if path and path.exists():
        st.download_button(
            label=label,
            data=path.read_bytes(),
            file_name=filename,
            mime=mime,
            use_container_width=True
        )
    else:
        st.button(
            label,
            disabled=True,
            use_container_width=True,
            help="This report file is not available."
        )


def render_milestone4_dashboard(
    reports_dir,
    panel="#121a27",
    text_color="#e7ecf3",
    line_color="#243246"
):
    st.markdown(
        "## Executive Construction Risk Dashboard"
    )

    st.caption(
        "Unified intelligence from the BuildSure AI agent network."
    )

    result, report_file = _load_latest_report(reports_dir)

    if result is None:
        st.info(
            "No Milestone 4 orchestration report is available yet. "
            "Run the Milestone 4 orchestrator first."
        )
        return

    intelligence = result.get("risk_intelligence", {})

    if not intelligence:
        st.error(
            "The latest orchestration report does not contain "
            "risk intelligence data."
        )
        return

    st.caption(
        f"Site: {result.get('site_name', 'Not available')} | "
        f"Generated: {result.get('generated_at', 'Not available')}"
    )

    st.caption(f"Source report: {report_file.name}")

    score = intelligence.get("overall_risk_score", 0)
    category = intelligence.get("risk_category", "Unknown")
    assessment_status = intelligence.get(
        "assessment_status", "Unknown"
    )

    st.markdown("---")
    st.markdown("### Executive Risk Summary")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Overall Construction Risk",
        f"{score}/100"
    )

    c2.metric(
        "Risk Classification",
        category
    )

    c3.metric(
        "Assessment Coverage",
        assessment_status
    )

    component_scores = intelligence.get(
        "component_scores", {}
    )

    st.markdown("---")
    st.markdown("### Risk Intelligence Breakdown")

    if component_scores:
        component_df = pd.DataFrame([
            {
                "Risk Category": name.title(),
                "Risk Score": float(value)
            }
            for name, value in component_scores.items()
            if value is not None
        ])

        if not component_df.empty:
            fig = px.bar(
                component_df,
                x="Risk Category",
                y="Risk Score",
                color="Risk Score",
                range_y=[0, 100],
                text="Risk Score",
                title="Component-wise Risk Assessment",
                color_continuous_scale=[
                    "#3fb27f",
                    "#e0c341",
                    "#f2713b",
                    "#d6384a"
                ]
            )

            fig.update_traces(
                texttemplate="%{text:.1f}",
                textposition="outside",
                cliponaxis=False
            )

            fig.update_layout(
                paper_bgcolor=panel,
                plot_bgcolor=panel,
                font=dict(color=text_color),
                yaxis=dict(
                    title="Risk Score",
                    range=[0, 110],
                    gridcolor=line_color
                ),
                xaxis=dict(
                    title="Assessment Category",
                    gridcolor=line_color
                ),
                coloraxis_showscale=False,
                margin=dict(l=20, r=20, t=65, b=35)
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.dataframe(
                component_df,
                use_container_width=True,
                hide_index=True
            )
    else:
        st.warning(
            "No component risk scores are available."
        )

    st.markdown("---")
    st.markdown("### Agent Network Status")

    agent_outputs = intelligence.get("agent_outputs", {})

    agent_names = [
        ("Site Risk Agent", "site_risk_assessment"),
        ("Compliance Agent", "compliance_assessment"),
        ("Regulatory Validator", "regulatory_validation"),
        ("Insurance Agent", "insurance_assessment")
    ]

    status_cols = st.columns(4)

    for col, (name, key) in zip(status_cols, agent_names):
        output = agent_outputs.get(key)

        with col:
            if isinstance(output, dict) and output:
                st.success(name)
                st.caption("Assessment available")
            else:
                st.warning(name)
                st.caption("Output unavailable")

    report_files = result.get("report_files", {})

    st.markdown("---")
    st.markdown("### Executive Recommendations")

    recommendations = intelligence.get(
        "recommendations", []
    )

    if recommendations:
        for index, recommendation in enumerate(
            recommendations, start=1
        ):
            st.write(f"**{index}.** {recommendation}")
    else:
        st.info("No recommendations were generated.")

    st.markdown("---")
    st.markdown("### Detailed Agent Assessments")

    for name, key in agent_names:
        output = agent_outputs.get(key)

        with st.expander(name):
            if output:
                st.json(output)
            else:
                st.info("No assessment output is available.")

    st.markdown("---")
    st.markdown("### Executive Report Centre")

    base_dir = Path(reports_dir).resolve().parent

    json_path = _resolve_report_path(
        report_files.get("json"), base_dir
    )

    csv_path = _resolve_report_path(
        report_files.get("csv"), base_dir
    )

    pdf_path = _resolve_report_path(
        report_files.get("pdf"), base_dir
    )

    d1, d2, d3 = st.columns(3)

    with d1:
        _show_download(
            "Download JSON Report",
            json_path,
            "application/json",
            "BuildSure_Executive_Report.json"
        )

    with d2:
        _show_download(
            "Download CSV Report",
            csv_path,
            "text/csv",
            "BuildSure_Executive_Report.csv"
        )

    with d3:
        _show_download(
            "Download PDF Report",
            pdf_path,
            "application/pdf",
            "BuildSure_Executive_Report.pdf"
        )

    st.markdown("---")

    st.caption(
        intelligence.get(
            "assessment_notice",
            "Decision-support prototype. Human verification is required."
        )
    )

    st.caption(
        intelligence.get(
            "risk_model_note",
            "Risk scores are prototype indicators and should be "
            "interpreted with the underlying agent evidence."
        )
    )
