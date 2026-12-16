
from datetime import datetime
from pathlib import Path
import json

from agents.site_risk_agent import SiteRiskAgent
from agents.milestone3_workflow import Milestone3Workflow
from agents.risk_intelligence_engine import RiskIntelligenceEngine
from agents.reporting_agent import ReportingAgent


class Milestone4Orchestrator:
    """
    BuildSure AI - Milestone 4 Agent Orchestrator

    Coordinates:
    1. Site Risk Agent
    2. Compliance Agent through Milestone 3 Workflow
    3. Regulatory Validator through Milestone 3 Workflow
    4. Insurance Agent through Milestone 3 Workflow
    5. Risk Intelligence Engine
    6. Reporting Agent

    This is a prototype decision-support workflow.
    """

    def __init__(self, reports_dir="reports"):
        self.reports_dir = Path(reports_dir)
        self.reports_dir.mkdir(parents=True, exist_ok=True)

        self.site_risk_agent = SiteRiskAgent()
        self.milestone3_workflow = Milestone3Workflow()
        self.risk_engine = RiskIntelligenceEngine()
        self.reporting_agent = ReportingAgent(
            output_dir=self.reports_dir
        )

    @staticmethod
    def _safety_risk_score(compliance):
        """
        Derive worker-level safety risk.

        Non-compliant workers contribute 100 risk points.
        Workers needing review contribute 50 risk points.
        Compliant workers contribute 0 risk points.
        """

        total = compliance.get("total_workers", 0)

        if total <= 0:
            return None

        non_compliant = compliance.get(
            "non_compliant_workers", 0
        )
        needs_review = compliance.get(
            "workers_needing_review", 0
        )

        score = (
            non_compliant * 100
            + needs_review * 50
        ) / total

        return round(min(100, max(0, score)), 2)

    @staticmethod
    def _compliance_risk_score(regulatory):
        """
        Convert regulatory validation status into
        a normalized risk score.
        """

        status = str(
            regulatory.get("overall_status", "")
        ).strip().upper()

        if status == "COMPLIANT":
            return 0.0

        if status in ("REQUIRES REVIEW", "REQUIRES_REVIEW"):
            return 50.0

        if status == "NON-COMPLIANT":
            return 100.0

        # Do not silently treat unknown status as low risk.
        return None

    def execute(
        self,
        workers,
        site_data=None,
        detections=None,
        site_name="Construction Site",
        source_metadata=None,
    ):
        """
        Execute the complete Milestone 4 workflow.

        workers:
            Worker-level PPE records from Milestone 2.

        site_data:
            Environmental readings for the Site Risk Agent.

        detections:
            Optional image-level YOLO detection counts.

        site_name:
            Construction site identifier/name.
        """

        if not isinstance(workers, list) or not workers:
            raise ValueError(
                "Valid Milestone 2 worker records are required."
            )

        if site_data is None:
            site_data = {}

        if not isinstance(site_data, dict):
            raise ValueError("site_data must be a dictionary.")

        site_data = {
            **site_data,
            "site_name": site_name
        }

        if detections is not None and not isinstance(detections, dict):
            raise ValueError("detections must be a dictionary or None.")

        print("\n" + "=" * 60)
        print("BUILDSURE AI - MILESTONE 4 ORCHESTRATION")
        print("=" * 60)

        print("\n[1/5] Running Site Risk Agent...")

        site_assessment = self.site_risk_agent.assess(
            site=site_data,
            detections=detections
        )

        site_score = site_assessment["score"]

        print("Site Risk Score:", site_score)
        print("Site Risk Category:", site_assessment["risk_level"])

        print("\n[2/5] Executing Milestone 3 Workflow...")

        milestone3_result = (
            self.milestone3_workflow.execute_from_workers(
                workers=workers,
                site_name=site_name,
                site_risk_score=site_score,
                source_metadata=source_metadata or {}
            )
        )

        compliance = milestone3_result[
            "compliance_assessment"
        ]

        regulatory = milestone3_result[
            "regulatory_validation"
        ]

        insurance = milestone3_result[
            "insurance_assessment"
        ]

        print("\n[3/5] Preparing Risk Intelligence Inputs...")

        safety_score = self._safety_risk_score(compliance)

        compliance_score = self._compliance_risk_score(
            regulatory
        )

        insurance_score = insurance.get(
            "insurance_risk_score"
        )

        assessments = {
            "safety": safety_score,
            "site": site_score,
            "compliance": compliance_score,
            "insurance": insurance_score
        }

        available = {
            key: value
            for key, value in assessments.items()
            if value is not None
        }

        print("Available Risk Assessments:", available)

        print("\n[4/5] Running Construction Risk Intelligence Engine...")

        intelligence = self.risk_engine.analyze_site(
            site_name=site_name,
            assessments=assessments
        )

        print(
            "Overall Risk Score:",
            intelligence["overall_risk_score"]
        )

        print(
            "Overall Risk Category:",
            intelligence["risk_category"]
        )

        # Add detailed outputs from the original agents.
        intelligence["agent_outputs"] = {
            "site_risk_assessment": site_assessment,
            "compliance_assessment": compliance,
            "regulatory_validation": regulatory,
            "insurance_assessment": insurance
        }

        intelligence["risk_model_note"] = (
            "Prototype weighted risk indicator. Safety and "
            "compliance inputs are derived from related worker "
            "and regulatory evidence. Insurance assessment also "
            "uses compliance and site-risk information. These "
            "inputs are therefore not statistically independent."
        )

        intelligence["assessment_notice"] = (
            "Decision-support prototype only. Results require "
            "human review and do not constitute statutory "
            "certification or professional insurance underwriting."
        )

        print("\n[5/5] Generating Executive Reports...")

        report_result = self.reporting_agent.generate_report(
            intelligence
        )

        pdf_path = self.reporting_agent.generate_pdf_report(
            report_result["report"]
        )

        # Save a separate complete orchestration record.
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        orchestration_path = (
            self.reports_dir
            / f"milestone4_complete_{timestamp}.json"
        )

        final_result = {
            "platform": "BuildSure AI",
            "module": "Milestone 4 - Reporting Intelligence",
            "site_name": site_name,
            "generated_at": datetime.now().isoformat(
                timespec="seconds"
            ),
            "risk_intelligence": intelligence,
            "report_files": {
                "json": report_result["json_path"],
                "csv": report_result["csv_path"],
                "pdf": pdf_path
            },
            "assessment_notice": intelligence[
                "assessment_notice"
            ]
        }

        with orchestration_path.open(
            "w", encoding="utf-8"
        ) as file:
            json.dump(
                final_result,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("\n" + "=" * 60)
        print("MILESTONE 4 ORCHESTRATION COMPLETED")
        print("=" * 60)

        print("Site:", site_name)
        print(
            "Overall Risk:",
            intelligence["overall_risk_score"]
        )
        print(
            "Risk Category:",
            intelligence["risk_category"]
        )

        print("\nGENERATED REPORTS")
        print("-" * 40)
        print("JSON:", report_result["json_path"])
        print("CSV :", report_result["csv_path"])
        print("PDF :", pdf_path)
        print("Full Workflow:", orchestration_path)

        return final_result


if __name__ == "__main__":

    # Demonstration worker records.
    # Replace these with actual Milestone 2 Safety Agent outputs.

    demo_workers = [
        {
            "worker_id": "W001",
            "ppe": {
                "mask": True,
                "hardhat": True,
                "safety_vest": True
            }
        },
        {
            "worker_id": "W002",
            "ppe": {
                "mask": False,
                "hardhat": True,
                "safety_vest": True
            }
        },
        {
            "worker_id": "W003",
            "ppe": {
                "mask": True,
                "hardhat": None,
                "safety_vest": True
            }
        }
    ]

    demo_site_data = {
        "temperature_c": 38,
        "wind_speed_kmh": 20,
        "dust_level_ug_m3": 120,
        "noise_db": 88,
        "rainfall_mm": 0
    }

    demo_detections = {
        "NO-Hardhat": 1,
        "NO-Mask": 2,
        "machinery": 3,
        "vehicle": 1
    }

    orchestrator = Milestone4Orchestrator()

    orchestrator.execute(
        workers=demo_workers,
        site_data=demo_site_data,
        detections=demo_detections,
        site_name="Chennai North",
        source_metadata={
            "source": "Milestone 2 demonstration",
            "data_type": "sample worker records"
        }
    )
