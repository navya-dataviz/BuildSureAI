
class SafetyAgent:
    """
    Safety Intelligence Agent
    Evaluates worker safety conditions and generates
    risk assessments, alerts and recommendations.
    """

    def __init__(self):
        self.agent_name = "BuildSure Safety Agent"

        self.recommendations = {
            "helmet": "Worker must wear a certified safety helmet.",
            "hard_hat": "Worker must wear a certified safety helmet.",
            "safety_vest": "Worker must wear a reflective safety vest.",
            "vest": "Worker must wear a reflective safety vest.",
            "gloves": "Worker must wear appropriate protective gloves.",
            "boots": "Worker must wear protective safety footwear.",
            "mask": "Worker must wear the required protective mask.",
            "zone_violation": "Restrict access to the unauthorized safety zone.",
            "unsafe_behavior": "Stop the unsafe activity and conduct a safety inspection."
        }

    def evaluate_worker(self, worker_data):

        worker_id = worker_data.get("worker_id", "Unknown")

        missing_ppe = worker_data.get("missing_ppe", [])

        unsafe_behavior = worker_data.get(
            "unsafe_behavior", False
        )

        zone_violation = worker_data.get(
            "zone_violation", False
        )

        alerts = []
        recommendations = []

        # PPE compliance evaluation
        for item in missing_ppe:

            item = str(item).lower()

            alerts.append({
                "type": "PPE Violation",
                "description": f"Missing {item}",
                "severity": "High"
            })

            recommendation = self.recommendations.get(
                item,
                f"Provide the required protective equipment: {item}."
            )

            recommendations.append(recommendation)

        # Unsafe behavior evaluation
        if unsafe_behavior:

            alerts.append({
                "type": "Unsafe Behavior",
                "description": "Unsafe worker activity detected",
                "severity": "Critical"
            })

            recommendations.append(
                self.recommendations["unsafe_behavior"]
            )

        # Safety zone evaluation
        if zone_violation:

            alerts.append({
                "type": "Zone Violation",
                "description": "Worker entered a restricted safety zone",
                "severity": "High"
            })

            recommendations.append(
                self.recommendations["zone_violation"]
            )

        # Calculate risk level
        if any(a["severity"] == "Critical" for a in alerts):
            risk_level = "Critical"

        elif alerts:
            risk_level = "High"

        else:
            risk_level = "Safe"

        return {
            "worker_id": worker_id,
            "risk_level": risk_level,
            "alerts": alerts,
            "recommendations": recommendations,
            "status": "Violation Detected" if alerts else "Compliant"
        }

    def analyze_site(self, workers):

        results = [
            self.evaluate_worker(worker)
            for worker in workers
        ]

        total_workers = len(results)

        compliant_workers = sum(
            1 for worker in results
            if worker["status"] == "Compliant"
        )

        violation_count = sum(
            len(worker["alerts"])
            for worker in results
        )

        compliance_rate = (
            (compliant_workers / total_workers) * 100
            if total_workers > 0 else 0
        )

        return {
            "agent": self.agent_name,
            "total_workers": total_workers,
            "compliant_workers": compliant_workers,
            "workers_with_violations": (
                total_workers - compliant_workers
            ),
            "total_violations": violation_count,
            "compliance_rate": round(compliance_rate, 2),
            "worker_assessments": results
        }
