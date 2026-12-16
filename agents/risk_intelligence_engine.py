
class RiskIntelligenceEngine:
    """
    BuildSure AI - Construction Risk Intelligence Engine

    Combines safety, site, compliance and insurance
    assessments into a unified construction risk report.
    """

    def __init__(self):
        self.weights = {
            "safety": 0.30,
            "site": 0.25,
            "compliance": 0.25,
            "insurance": 0.20
        }

    def _normalize_score(self, value):
        """Ensure scores are between 0 and 100."""
        try:
            return max(0.0, min(100.0, float(value)))
        except (TypeError, ValueError):
            return None

    def classify_risk(self, score):
        if score < 25:
            return "Low"
        elif score < 50:
            return "Moderate"
        elif score < 75:
            return "High"
        return "Critical"

    def calculate_overall_risk(self, assessments):
        """
        Calculate weighted risk using available agent scores.
        Missing scores are excluded and remaining weights
        are proportionally normalized.
        """

        valid_scores = {}

        for category, weight in self.weights.items():
            score = self._normalize_score(
                assessments.get(category)
            )

            if score is not None:
                valid_scores[category] = {
                    "score": score,
                    "weight": weight
                }

        if not valid_scores:
            raise ValueError(
                "No valid assessment scores were provided."
            )

        total_weight = sum(
            item["weight"]
            for item in valid_scores.values()
        )

        overall_score = sum(
            item["score"] * item["weight"]
            for item in valid_scores.values()
        ) / total_weight

        return round(overall_score, 2)

    def generate_recommendations(self, assessments):
        recommendations = []

        safety = self._normalize_score(
            assessments.get("safety")
        )
        site = self._normalize_score(
            assessments.get("site")
        )
        compliance = self._normalize_score(
            assessments.get("compliance")
        )
        insurance = self._normalize_score(
            assessments.get("insurance")
        )

        if safety is not None and safety >= 50:
            recommendations.append(
                "Prioritize PPE compliance, worker protection "
                "and immediate hazard correction."
            )

        if site is not None and site >= 50:
            recommendations.append(
                "Inspect high-risk site zones and implement "
                "appropriate hazard control measures."
            )

        if compliance is not None and compliance >= 50:
            recommendations.append(
                "Review regulatory requirements and resolve "
                "all identified compliance violations."
            )

        if insurance is not None and insurance >= 50:
            recommendations.append(
                "Review insurance exposure and strengthen "
                "risk mitigation documentation."
            )

        if not recommendations:
            recommendations.append(
                "Continue routine monitoring and maintain "
                "existing safety and compliance practices."
            )

        return recommendations

    def analyze_site(self, site_name, assessments):
        """Generate a unified construction risk assessment."""

        overall_score = self.calculate_overall_risk(
            assessments
        )

        risk_category = self.classify_risk(overall_score)

        valid_scores = {
            key: self._normalize_score(value)
            for key, value in assessments.items()
            if key in self.weights
            and self._normalize_score(value) is not None
        }

        recommendations = self.generate_recommendations(
            assessments
        )

        return {
            "site_name": site_name,
            "overall_risk_score": overall_score,
            "risk_category": risk_category,
            "component_scores": valid_scores,
            "recommendations": recommendations,
            "assessments_available": len(valid_scores),
            "assessment_status": (
                "Complete"
                if len(valid_scores) == 4
                else "Partial"
            )
        }
