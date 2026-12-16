
from datetime import datetime
from pathlib import Path
import json


class ComplianceAgent:
    """
    Evaluates construction-site PPE compliance using Safety Agent data.

    True  = PPE present
    False = PPE missing
    None  = Unable to verify

    This is a configurable prototype, not legal certification.
    """

    DEFAULT_RULES = {
        "mask": {"name": "Safety Mask", "required": True},
        "hardhat": {"name": "Hardhat", "required": True},
        "safety_vest": {"name": "Safety Vest", "required": True},
    }

    ALIASES = {
        "mask": ["mask", "safety_mask"],
        "hardhat": ["hardhat", "helmet", "safety_helmet"],
        "safety_vest": [
            "safety_vest",
            "vest",
            "high_visibility_vest",
        ],
    }

    def __init__(self, rules=None):
        self.rules = rules or self.DEFAULT_RULES

    @staticmethod
    def parse_ppe_value(value):
        """Convert Safety Agent labels into True, False or None."""

        if value is True or value is False:
            return value

        if value is None:
            return None

        if isinstance(value, (int, float)):
            if value == 1:
                return True
            if value == 0:
                return False
            return None

        if isinstance(value, dict):
            for key in ("detected", "present", "status", "value"):
                if key in value:
                    return ComplianceAgent.parse_ppe_value(value[key])
            return None

        if isinstance(value, str):
            value = value.strip().lower().replace("-", "_").replace(" ", "_")

            present_values = {
                "yes", "true", "present", "detected",
                "ppe_detected", "compliant",
            }

            missing_values = {
                "no", "false", "missing", "not_detected",
                "violation_detected", "non_compliant",
                "ppe_missing",
            }

            unknown_values = {
                "", "unknown", "unverified", "unable_to_verify",
                "not_checked", "not_available", "none", "null",
                "review", "needs_review",
            }

            if value in present_values:
                return True

            if value in missing_values:
                return False

            if value in unknown_values:
                return None

        return None

    def _get_worker_id(self, worker, index):
        return worker.get(
            "worker_id",
            worker.get("id", f"Worker {index + 1}")
        )

    def _get_ppe_status(self, worker):
        ppe = worker.get("ppe", {})

        if not isinstance(ppe, dict):
            ppe = {}

        combined = {**worker, **ppe}
        status = {}

        for item in self.rules:
            possible_keys = self.ALIASES.get(item, [item])
            found = False
            value = None

            for key in possible_keys:
                if key in combined:
                    value = combined[key]
                    found = True
                    break

            if not found:
                detected = combined.get("detected_ppe")

                if isinstance(detected, list):
                    detected_names = {
                        str(x).strip().lower().replace("-", "_").replace(" ", "_")
                        for x in detected
                    }
                    value = any(
                        key in detected_names
                        for key in possible_keys
                    )

            status[item] = self.parse_ppe_value(value)

        return status

    def evaluate_worker(self, worker, index=0):
        worker_id = self._get_worker_id(worker, index)
        ppe_status = self._get_ppe_status(worker)

        violations = []
        needs_review = []

        for item, rule in self.rules.items():
            if not rule.get("required", True):
                continue

            status = ppe_status.get(item)
            name = rule.get("name", item)

            if status is False:
                violations.append({
                    "rule": item,
                    "description": f"Missing {name}",
                    "severity": "High",
                })
            elif status is None:
                needs_review.append({
                    "rule": item,
                    "description": f"Unable to verify {name}",
                    "severity": "Review",
                })

        if violations:
            compliance_status = "Non-Compliant"
            risk_level = "High"
        elif needs_review:
            compliance_status = "Needs Review"
            risk_level = "Unverified"
        else:
            compliance_status = "Compliant"
            risk_level = "Low"

        return {
            "worker_id": worker_id,
            "ppe_status": ppe_status,
            "compliance_status": compliance_status,
            "risk_level": risk_level,
            "violations": violations,
            "needs_review": needs_review,
        }

    def evaluate_site(self, workers, site_name="Construction Site"):
        if not isinstance(workers, list):
            raise ValueError("workers must be a list of dictionaries")

        results = [
            self.evaluate_worker(worker, index)
            for index, worker in enumerate(workers)
            if isinstance(worker, dict)
        ]

        total = len(results)

        non_compliant = sum(
            r["compliance_status"] == "Non-Compliant"
            for r in results
        )
        compliant = sum(
            r["compliance_status"] == "Compliant"
            for r in results
        )
        needs_review = sum(
            r["compliance_status"] == "Needs Review"
            for r in results
        )

        return {
            "report_type": "PPE Compliance Assessment",
            "site_name": site_name,
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "total_workers": total,
            "compliant_workers": compliant,
            "non_compliant_workers": non_compliant,
            "workers_needing_review": needs_review,
            "compliance_percentage": (
                round(compliant / total * 100, 2) if total else 0
            ),
            "rules": self.rules,
            "worker_results": results,
            "assessment_note": (
                "Prototype assessment based on supplied detection data. "
                "Results require human verification and do not constitute "
                "legal certification."
            ),
        }

    def save_report(self, report, output_dir="reports"):
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = output_path / f"compliance_report_{timestamp}.json"

        with report_path.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4, ensure_ascii=False)

        return report_path
