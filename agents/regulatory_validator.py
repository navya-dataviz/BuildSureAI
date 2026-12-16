
from datetime import datetime
from pathlib import Path
import json


class RegulatoryValidator:
    """
    Configurable construction-site safety rule validator.

    These are project-level validation rules, not a complete
    representation of Indian statutory requirements.
    """

    DEFAULT_RULES = [
        {
            "rule_id": "PPE-001",
            "name": "Hardhat Protection",
            "field": "hardhat",
            "description": "Workers must have verified hardhat protection.",
            "mandatory": True,
        },
        {
            "rule_id": "PPE-002",
            "name": "Safety Mask",
            "field": "mask",
            "description": "Workers must have verified mask protection.",
            "mandatory": True,
        },
        {
            "rule_id": "PPE-003",
            "name": "Safety Vest",
            "field": "safety_vest",
            "description": "Workers must have verified safety vest protection.",
            "mandatory": True,
        },
    ]

    def __init__(self, rules=None):
        self.rules = rules if rules is not None else self.DEFAULT_RULES

    def validate(self, compliance_report):
        workers = compliance_report.get("worker_results", [])

        if not isinstance(workers, list):
            raise ValueError("Invalid worker_results in compliance report.")

        rule_results = []

        for rule in self.rules:
            field = rule["field"]

            passed = []
            failed = []
            review = []

            for worker in workers:
                worker_id = worker.get("worker_id", "Unknown")

                ppe_status = worker.get("ppe_status", {})
                status = ppe_status.get(field)

                if status is True:
                    passed.append(worker_id)
                elif status is False:
                    failed.append(worker_id)
                else:
                    review.append(worker_id)

            total = len(workers)

            if failed:
                status = "FAIL"
            elif review:
                status = "REVIEW"
            else:
                status = "PASS"

            rule_results.append({
                "rule_id": rule["rule_id"],
                "rule_name": rule["name"],
                "description": rule["description"],
                "mandatory": rule.get("mandatory", True),
                "status": status,
                "total_workers": total,
                "passed_count": len(passed),
                "failed_count": len(failed),
                "review_count": len(review),
                "passed_workers": passed,
                "failed_workers": failed,
                "workers_needing_review": review,
            })

        total_rules = len(rule_results)

        passed_rules = sum(
            r["status"] == "PASS" for r in rule_results
        )

        failed_rules = sum(
            r["status"] == "FAIL" for r in rule_results
        )

        review_rules = sum(
            r["status"] == "REVIEW" for r in rule_results
        )

        if failed_rules:
            overall_status = "NON-COMPLIANT"
        elif review_rules:
            overall_status = "REQUIRES REVIEW"
        else:
            overall_status = "COMPLIANT"

        return {
            "report_type": "Regulatory Validation Report",
            "site_name": compliance_report.get(
                "site_name", "Construction Site"
            ),
            "generated_at": datetime.now().isoformat(
                timespec="seconds"
            ),
            "overall_status": overall_status,
            "total_rules": total_rules,
            "passed_rules": passed_rules,
            "failed_rules": failed_rules,
            "rules_needing_review": review_rules,
            "rule_results": rule_results,
            "validation_basis": (
                "Configurable project-level PPE safety rules "
                "evaluated against supplied worker detection data."
            ),
            "legal_notice": (
                "This prototype does not certify compliance with "
                "Indian laws or regulations. Applicable statutory "
                "requirements must be verified by a qualified "
                "safety or compliance professional."
            ),
        }

    def save_report(self, report, output_dir="reports"):
        folder = Path(output_dir)
        folder.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = folder / f"regulatory_validation_{timestamp}.json"

        with path.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4, ensure_ascii=False)

        return path
