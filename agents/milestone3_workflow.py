
from datetime import datetime
from pathlib import Path
import json

from agents.compliance_agent import ComplianceAgent
from agents.insurance_agent import InsuranceAgent
from agents.regulatory_validator import RegulatoryValidator


class Milestone3Workflow:

    def __init__(self):
        self.compliance_agent = ComplianceAgent()
        self.insurance_agent = InsuranceAgent()
        self.regulatory_validator = RegulatoryValidator()
        self.reports_dir = Path("reports")

    def load_latest_compliance_report(self):
        files = sorted(
            self.reports_dir.glob("compliance_report_*.json"),
            key=lambda f: f.stat().st_mtime,
            reverse=True
        )

        if not files:
            raise FileNotFoundError(
                "No compliance report found. Run the Compliance Agent first."
            )

        with files[0].open("r", encoding="utf-8") as file:
            return json.load(file)

    def execute_from_workers(
        self,
        workers,
        site_name="Construction Site",
        site_risk_score=None,
        source_metadata=None,
    ):
        """
        Run Milestone 3 directly from Milestone 2 worker results.
        """

        if not isinstance(workers, list):
            raise ValueError("workers must be a list")

        if not workers:
            raise ValueError(
                "No worker records received from Milestone 2."
            )

        canonical_workers = []

        aliases = {
            "mask": ["mask", "safety_mask"],
            "hardhat": ["hardhat", "helmet", "safety_helmet"],
            "safety_vest": [
                "safety_vest",
                "vest",
                "high_visibility_vest",
            ],
        }

        for index, worker in enumerate(workers):
            if not isinstance(worker, dict):
                continue

            ppe = worker.get("ppe", {})
            if not isinstance(ppe, dict):
                ppe = {}

            combined = {**worker, **ppe}

            canonical = {
                "worker_id": worker.get(
                    "worker_id",
                    worker.get("id", f"Worker {index + 1}")
                )
            }

            for target, possible_keys in aliases.items():
                raw_value = None

                for key in possible_keys:
                    if key in combined:
                        raw_value = combined[key]
                        break

                canonical[target] = (
                    self.compliance_agent.parse_ppe_value(raw_value)
                )

            canonical_workers.append(canonical)

        if not canonical_workers:
            raise ValueError("No valid worker dictionaries were received.")

        compliance = self.compliance_agent.evaluate_site(
            canonical_workers,
            site_name=site_name
        )

        compliance["source"] = "Milestone 2 worker safety analysis"
        compliance["source_metadata"] = source_metadata or {}

        compliance_path = self.compliance_agent.save_report(
            compliance,
            output_dir=self.reports_dir
        )

        print("\nMilestone 2 → Milestone 3 Integration")
        print("Workers received:", len(canonical_workers))
        print("Compliance report:", compliance_path)

        return self.execute(
            compliance_report=compliance,
            site_risk_score=site_risk_score
        )

    def execute(self, compliance_report=None, site_risk_score=None):

        if compliance_report is None:
            compliance_report = self.load_latest_compliance_report()

        print("\nBUILDSURE AI - MILESTONE 3 WORKFLOW")
        print("=" * 50)

        site_name = compliance_report.get(
            "site_name", "Construction Site"
        )

        print("Site:", site_name)

        print("\n[1/3] Loading Compliance Assessment...")

        compliance = compliance_report

        print(
            "Compliance Percentage:",
            compliance["compliance_percentage"]
        )
        print(
            "Non-Compliant Workers:",
            compliance["non_compliant_workers"]
        )
        print(
            "Workers Needing Review:",
            compliance["workers_needing_review"]
        )

        print("\n[2/3] Running Regulatory Validator...")

        regulatory = self.regulatory_validator.validate(compliance)

        print("Regulatory Status:", regulatory["overall_status"])

        print("\n[3/3] Running Insurance Agent...")

        insurance = self.insurance_agent.assess_site(
            compliance_report=compliance,
            site_name=site_name,
            site_risk_score=site_risk_score
        )

        print("Insurance Risk Score:", insurance["insurance_risk_score"])
        print("Insurance Risk Category:", insurance["insurance_risk_category"])

        overall_compliance = (
            "NON-COMPLIANT"
            if compliance["non_compliant_workers"] > 0
            else (
                "REQUIRES REVIEW"
                if compliance["workers_needing_review"] > 0
                else "COMPLIANT"
            )
        )

        consolidated = {
            "platform": "BuildSure AI",
            "module": "Milestone 3 - Compliance & Insurance Intelligence",
            "site_name": site_name,
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "source": compliance.get("source", "Compliance report"),
            "source_metadata": compliance.get("source_metadata", {}),
            "compliance_assessment": compliance,
            "regulatory_validation": regulatory,
            "insurance_assessment": insurance,
            "overall_summary": {
                "compliance_status": overall_compliance,
                "regulatory_status": regulatory["overall_status"],
                "insurance_risk_score": insurance["insurance_risk_score"],
                "insurance_risk_category": insurance[
                    "insurance_risk_category"
                ],
            },
            "assessment_notice": (
                "Prototype decision-support output. Not a statutory "
                "compliance certificate or professional insurance "
                "underwriting decision."
            )
        }

        self.reports_dir.mkdir(parents=True, exist_ok=True)

        regulatory_path = self.regulatory_validator.save_report(regulatory)
        insurance_path = self.insurance_agent.save_assessment(insurance)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        consolidated_path = (
            self.reports_dir / f"milestone3_complete_{timestamp}.json"
        )

        with consolidated_path.open("w", encoding="utf-8") as file:
            json.dump(consolidated, file, indent=4, ensure_ascii=False)

        print("\n" + "=" * 50)
        print("MILESTONE 3 WORKFLOW COMPLETED")
        print("=" * 50)
        print("Regulatory Report:", regulatory_path)
        print("Insurance Report:", insurance_path)
        print("Consolidated Report:", consolidated_path)

        print("\nFINAL SITE INTELLIGENCE SUMMARY")
        print("-" * 40)

        for key, value in consolidated["overall_summary"].items():
            print(f"{key}: {value}")

        return consolidated


if __name__ == "__main__":
    workflow = Milestone3Workflow()
    workflow.execute()
