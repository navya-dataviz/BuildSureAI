from typing import Dict, Optional, Any

class SiteRiskAgent:
    """
    Explainable rule-based Site Risk Agent prototype.
    Workflow: Observe -> Analyse -> Decide -> Act.
    Image detections are image-level signals, not worker-level PPE verification.
    """

    PPE_WEIGHTS = {
        "NO-Hardhat": 30,
        "NO-Safety Vest": 25,
        "NO-Mask": 15,
    }

    def classify(self, score: int) -> str:
        if score == 0:
            return "No detected hazard"
        if score <= 24:
            return "Low"
        if score <= 49:
            return "Medium"
        if score <= 74:
            return "High"
        return "Critical"

    def assess_environment(self, site: Dict[str, Any]):
        hazards = []
        recommendations = []
        score = 0

        temp = float(site.get("temperature_c", 0) or 0)
        wind = float(site.get("wind_speed_kmh", 0) or 0)
        dust = float(site.get("dust_level_ug_m3", 0) or 0)
        noise = float(site.get("noise_db", 0) or 0)
        rain = float(site.get("rainfall_mm", 0) or 0)

        if temp > 40:
            score += 20
            hazards.append("Extreme heat")
            recommendations.append("Provide hydration, shaded rest breaks and heat-stress monitoring.")
        elif temp > 35:
            score += 10
            hazards.append("Elevated temperature")
            recommendations.append("Provide drinking water and monitor workers for heat stress.")

        if wind > 45:
            score += 20
            hazards.append("High wind")
            recommendations.append("Pause exposed lifting or work-at-height activities and secure loose materials.")
        elif wind > 30:
            score += 10
            hazards.append("Moderate-high wind")
            recommendations.append("Review lifting and work-at-height precautions.")

        if dust > 150:
            score += 20
            hazards.append("High dust")
            recommendations.append("Control dust at source and verify suitable respiratory protection.")
        elif dust > 100:
            score += 10
            hazards.append("Elevated dust")
            recommendations.append("Use dust suppression and check respiratory protection requirements.")

        if noise > 90:
            score += 20
            hazards.append("Excessive noise")
            recommendations.append("Reduce exposure time and enforce suitable hearing protection.")
        elif noise > 85:
            score += 10
            hazards.append("Elevated noise")
            recommendations.append("Check noise controls and hearing-protection requirements.")

        if rain > 10:
            score += 20
            hazards.append("Heavy rainfall")
            recommendations.append("Inspect slippery surfaces, drainage and electrical-work precautions.")
        elif rain > 5:
            score += 10
            hazards.append("Rainfall")
            recommendations.append("Inspect walking surfaces and adjust outdoor work as needed.")

        return min(score, 100), hazards, recommendations

    def assess(self, site: Dict[str, Any], detections: Optional[Dict[str, int]] = None):
        # OBSERVE
        env_score, env_hazards, recommendations = self.assess_environment(site)
        detection_counts = detections or {}
        ppe_hazards = []
        image_score = 0

        for class_name, weight in self.PPE_WEIGHTS.items():
            count = int(detection_counts.get(class_name, 0) or 0)
            if count > 0:
                image_score += count * weight
                ppe_hazards.append(f"{class_name} detections: {count}")

        image_score = min(image_score, 100)

        # ANALYSE
        if detections is None:
            combined_score = env_score
            score_method = "Environmental sample data only"
        else:
            combined_score = round((env_score * 0.4) + (image_score * 0.6))
            score_method = "Prototype blend: 40% environmental + 60% image-level PPE signals"

        combined_score = min(combined_score, 100)
        hazards = env_hazards + ppe_hazards

        if detection_counts.get("NO-Hardhat", 0):
            recommendations.append("Verify helmet compliance; pause the affected task until PPE is checked.")
        if detection_counts.get("NO-Safety Vest", 0):
            recommendations.append("Verify high-visibility vest use in the affected work area.")
        if detection_counts.get("NO-Mask", 0):
            recommendations.append("Check site respiratory-protection policy and provide required protection.")

        if detection_counts.get("machinery", 0) or detection_counts.get("vehicle", 0):
            recommendations.append("Review pedestrian-equipment separation, marked routes and spotter arrangements.")

        context_signals = []
        for context_class in ("machinery", "vehicle", "Safety Cone"):
            count = int(detection_counts.get(context_class, 0) or 0)
            if count:
                context_signals.append(f"{context_class}: {count} detected (context only; verify scene)")

        if not hazards:
            recommendations.append("No configured hazard threshold was triggered; continue routine monitoring.")

        # DECIDE
        risk_level = self.classify(combined_score)

        # ACT
        if risk_level in ("High", "Critical"):
            action = "Raise a priority safety alert and request supervisor review."
        elif risk_level == "Medium":
            action = "Notify the site supervisor and review the recommended controls."
        elif risk_level == "Low":
            action = "Record the observation and continue monitoring."
        else:
            action = "Record the assessment; no configured hazard was detected."

        recommendations = list(dict.fromkeys(recommendations))

        return {
            "score": combined_score,
            "risk_level": risk_level,
            "environment_score": env_score,
            "image_score": image_score,
            "score_method": score_method,
            "hazards": hazards,
            "context_signals": context_signals,
            "recommendations": recommendations,
            "action": action,
            "trace": {
                "Observe": f"Site: {site.get('site_name', site.get('site_id', 'Selected site'))}; environmental readings reviewed; {len(detection_counts)} detection classes supplied.",
                "Analyse": f"Environmental score {env_score}/100; image PPE signal score {image_score}/100. {score_method}.",
                "Decide": f"Assigned {risk_level} risk with combined score {combined_score}/100.",
                "Act": action,
            },
        }
