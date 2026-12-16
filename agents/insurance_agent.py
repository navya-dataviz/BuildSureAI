
from datetime import datetime
from pathlib import Path
import json


class InsuranceAgent:
    """
    Generates an indicative construction-site insurance
    risk assessment using compliance and site-risk data.

    This is a prototype decision-support tool, not an
    insurance underwriting or premium calculation system.
    """

    def __init__(self):
        self.thresholds = {
            "Low": (0, 20),
            "Moderate": (21, 40),
            "High": (41, 65),
            "Critical": (66, 100),
        }

    def calculate_risk_score(
        self,
        compliance_report,
        site_risk_score=None
    ):
        total = compliance_report.get("total_workers", 0)

        if total <= 0:
            raise ValueError(
                "Compliance report must contain at least one worker."
            )

        non_compliant = compliance_report.get(
            "non_compliant_workers", 0
        )

        needs_review = compliance_report.get(
            "workers_needing_review", 0
        )

        if not 0 <= non_compliant <= total:
            raise ValueError("Invalid non-compliant worker count.")

        if not 0 <= needs_review <= total:
            raise ValueError("Invalid review worker count.")

        if non_compliant + needs_review > total:
            raise ValueError("Worker categories exceed total workers.")

        # Calculate individual risk indicators.
        non_compliance_rate = non_compliant / total * 100
        review_rate = needs_review / total * 100

        # Assign weights only to available data.
        weighted_score = (
            non_compliance_rate * 0.60
            + review_rate * 0.20
        )

        available_weight = 0.80

        if site_risk_score is not None:
            site_risk_score = float(site_risk_score)

            if not 0 <= site_risk_score <= 100:
                raise ValueError(
                    "Site risk score must be between 0 and 100."
                )

            weighted_score += site_risk_score * 0.20
            available_weight += 0.20

        final_score = weighted_score / available_weight

        return round(final_score, 2)

    def classify_risk(self, score):
        for level, (minimum, maximum) in self.thresholds.items():
            if minimum <= score <= maximum:
                return level

        return "Critical"

    def generate_risk_factors(
        self,
        compliance_report,
        site_risk_score=None
    ):
        factors = []
        recommendations = []

        total = compliance_report.get("total_workers", 0)

        non_compliant = compliance_report.get(
            "non_compliant_workers", 0
        )

        needs_review = compliance_report.get(
            "workers_needing_review", 0
        )

        if non_compliant > 0:
            factors.append({
                "factor": "PPE Non-Compliance",
                "affected_workers": non_compliant,
                "severity": "High",
            })

            recommendations.append(
                "Provide mandatory PPE training and verify "
                "hardhat, mask and safety vest usage."
            )

        if needs_review > 0:
            factors.append({
                "factor": "Unverified PPE Status",
                "affected_workers": needs_review,
                "severity": "Review",
            })

            recommendations.append(
                "Conduct manual safety inspections for workers "
                "whose PPE status could not be verified."
            )

        if site_risk_score is not None and site_risk_score >= 66:
            factors.append({
                "factor": "High Site Risk Score",
                "score": site_risk_score,
                "severity": "Critical",
            })

            recommendations.append(
                "Investigate high-risk site conditions and "
                "implement immediate hazard controls."
            )

        elif site_risk_score is not None and site_risk_score >= 41:
            factors.append({
                "factor": "Elevated Site Risk Score",
                "score": site_risk_score,
                "severity": "High",
            })

            recommendations.append(
                "Review site hazards and strengthen preventive "
                "safety controls."
            )

        if non_compliant == 0 and needs_review == 0:
            recommendations.append(
                "Continue routine PPE inspections and "
                "maintain safety documentation."
            )

        return factors, recommendations

    def assess_site(
        self,
        compliance_report,
        site_name=None,
        site_risk_score=None
    ):
        score = self.calculate_risk_score(
            compliance_report,
            site_risk_score
        )

        risk_level = self.classify_risk(score)

        factors, recommendations = self.generate_risk_factors(
            compliance_report,
            site_risk_score
        )

        total = compliance_report.get("total_workers", 0)

        assessment = {
            "report_type": "Construction Insurance Risk Assessment",
            "site_name": (
                site_name
                or compliance_report.get(
                    "site_name", "Construction Site"
                )
            ),
            "generated_at": datetime.now().isoformat(
                timespec="seconds"
            ),
            "insurance_risk_score": score,
            "insurance_risk_category": risk_level,
            "total_workers_assessed": total,
            "compliant_workers": compliance_report.get(
                "compliant_workers", 0
            ),
            "non_compliant_workers": compliance_report.get(
                "non_compliant_workers", 0
            ),
            "workers_needing_review": compliance_report.get(
                "workers_needing_review", 0
            ),
            "site_risk_score": site_risk_score,
            "risk_factors": factors,
            "recommended_actions": recommendations,
            "assessment_basis": (
                "PPE compliance indicators and optional site risk "
                "score. Available indicators are proportionally "
                "weighted when data is missing."
            ),
            "assessment_note": (
                "Indicative prototype assessment only. This is "
                "not an insurance policy decision, premium quote "
                "or professional underwriting assessment."
            ),
        }

        return assessment

    def save_assessment(
        self,
        assessment,
        output_dir="reports"
    ):
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        filename = f"insurance_assessment_{timestamp}.json"

        file_path = output_path / filename

        with file_path.open("w", encoding="utf-8") as file:
            json.dump(
                assessment,
                file,
                indent=4,
                ensure_ascii=False
            )

        return file_path
