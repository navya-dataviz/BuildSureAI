
import json
import csv
from pathlib import Path
from datetime import datetime


class ReportingAgent:
    """
    BuildSure AI - Reporting Agent

    Generates consolidated construction risk reports
    in JSON, CSV and PDF formats.
    """

    def __init__(self, output_dir="reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_executive_summary(self, assessment):
        score = assessment.get("overall_risk_score", 0)
        category = assessment.get("risk_category", "Unknown")
        site = assessment.get("site_name", "Unknown Site")

        if category == "Critical":
            priority = "Immediate management intervention required."
        elif category == "High":
            priority = "Urgent corrective action is recommended."
        elif category == "Moderate":
            priority = "Preventive action and regular monitoring are recommended."
        else:
            priority = "Continue routine safety monitoring."

        return {
            "site_name": site,
            "overall_risk_score": score,
            "risk_category": category,
            "management_priority": priority,
            "summary": (
                f"{site} has an overall construction risk score "
                f"of {score}/100 and is classified as {category} risk."
            )
        }

    def generate_report(self, assessment):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        site_name = assessment.get(
            "site_name", "Construction_Site"
        )

        safe_name = "".join(
            c if c.isalnum() or c in "-_" else "_"
            for c in site_name.replace(" ", "_")
        )

        executive_summary = self.generate_executive_summary(
            assessment
        )

        report = {
            "report_title": "BuildSure AI - Construction Risk Report",
            "generated_at": datetime.now().isoformat(),
            "report_id": f"BSR_{timestamp}",
            "executive_summary": executive_summary,
            "assessment_details": assessment,
            "recommendations": assessment.get(
                "recommendations", []
            )
        }

        # Save JSON report
        json_path = self.output_dir / (
            f"{safe_name}_{timestamp}.json"
        )

        with open(json_path, "w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        # Save CSV report
        csv_path = self.output_dir / (
            f"{safe_name}_{timestamp}.csv"
        )

        with open(csv_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            writer.writerow(["Metric", "Value"])
            writer.writerow(["Site", site_name])
            writer.writerow([
                "Overall Risk Score",
                assessment.get("overall_risk_score")
            ])
            writer.writerow([
                "Risk Category",
                assessment.get("risk_category")
            ])

            for key, value in assessment.get(
                "component_scores", {}
            ).items():
                writer.writerow([
                    f"{key.title()} Risk Score", value
                ])

            for index, recommendation in enumerate(
                assessment.get("recommendations", []), 1
            ):
                writer.writerow([
                    f"Recommendation {index}", recommendation
                ])

        return {
            "report": report,
            "json_path": str(json_path),
            "csv_path": str(csv_path),
            "status": "success"
        }

    def generate_pdf_report(self, report):
        """Generate a professional PDF report."""

        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import (
                getSampleStyleSheet, ParagraphStyle
            )
            from reportlab.lib.units import inch
            from reportlab.platypus import (
                SimpleDocTemplate, Paragraph, Spacer,
                Table, TableStyle
            )
        except ImportError as exc:
            raise ImportError(
                "Install reportlab using: pip install reportlab"
            ) from exc

        summary = report["executive_summary"]
        assessment = report["assessment_details"]

        pdf_path = self.output_dir / (
            report["report_id"] + ".pdf"
        )

        document = SimpleDocTemplate(
            str(pdf_path),
            pagesize=A4,
            rightMargin=0.6 * inch,
            leftMargin=0.6 * inch,
            topMargin=0.6 * inch,
            bottomMargin=0.6 * inch
        )

        styles = getSampleStyleSheet()
        story = []

        story.append(Paragraph(
            "BUILDSURE AI",
            styles["Title"]
        ))

        story.append(Paragraph(
            "Construction Risk Intelligence Report",
            styles["Heading2"]
        ))

        story.append(Spacer(1, 18))

        story.append(Paragraph(
            f"<b>Report ID:</b> {report['report_id']}",
            styles["Normal"]
        ))

        story.append(Paragraph(
            f"<b>Generated:</b> {report['generated_at']}",
            styles["Normal"]
        ))

        story.append(Paragraph(
            f"<b>Construction Site:</b> {summary['site_name']}",
            styles["Normal"]
        ))

        story.append(Spacer(1, 18))

        story.append(Paragraph(
            "Executive Summary",
            styles["Heading2"]
        ))

        story.append(Paragraph(
            summary["summary"],
            styles["Normal"]
        ))

        story.append(Spacer(1, 10))

        story.append(Paragraph(
            f"<b>Risk Score:</b> "
            f"{summary['overall_risk_score']}/100",
            styles["Normal"]
        ))

        story.append(Paragraph(
            f"<b>Risk Category:</b> {summary['risk_category']}",
            styles["Normal"]
        ))

        story.append(Paragraph(
            f"<b>Management Priority:</b> "
            f"{summary['management_priority']}",
            styles["Normal"]
        ))

        story.append(Spacer(1, 18))

        story.append(Paragraph(
            "Component Risk Assessment",
            styles["Heading2"]
        ))

        table_data = [["Assessment", "Risk Score"]]

        for name, score in assessment.get(
            "component_scores", {}
        ).items():
            table_data.append([name.title(), str(score)])

        table = Table(table_data, colWidths=[3 * inch, 2 * inch])

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#172D48")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]))

        story.append(table)
        story.append(Spacer(1, 18))

        story.append(Paragraph(
            "Recommended Corrective Actions",
            styles["Heading2"]
        ))

        for index, recommendation in enumerate(
            assessment.get("recommendations", []), 1
        ):
            story.append(Paragraph(
                f"{index}. {recommendation}",
                styles["Normal"]
            ))
            story.append(Spacer(1, 6))

        story.append(Spacer(1, 18))

        story.append(Paragraph(
            "Generated by BuildSure AI. "
            "This report is based on the assessment data "
            "provided to the platform and should be reviewed "
            "by authorized site management personnel.",
            styles["Italic"]
        ))

        document.build(story)

        return str(pdf_path)
