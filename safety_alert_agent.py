
from pathlib import Path
from datetime import datetime
import json

# ==========================================
# CONFIGURATION
# ==========================================

REPORT_PATH = Path(
    "outputs/worker_monitoring/worker_safety_report.json"
)

OUTPUT_DIR = Path("outputs/safety_alerts")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# ALERT SEVERITY RULES
# ==========================================

SEVERITY_RULES = {
    "Missing Hardhat": {
        "severity": "CRITICAL",
        "message": "Worker detected without a hardhat."
    },
    "Missing Safety Vest": {
        "severity": "HIGH",
        "message": "Worker detected without a safety vest."
    },
    "Missing Mask": {
        "severity": "MEDIUM",
        "message": "Worker detected without a required mask."
    }
}

# ==========================================
# LOAD WORKER REPORT
# ==========================================

def load_worker_report():

    if not REPORT_PATH.exists():
        print("ERROR: Worker safety report not found.")
        print("Run worker_safety_monitor.py first.")
        return None

    with open(REPORT_PATH, "r", encoding="utf-8") as file:
        return json.load(file)

# ==========================================
# SAFETY ALERT AGENT
# ==========================================

def generate_safety_alerts(reports):

    alerts = []
    review_items = []

    timestamp = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )

    for worker in reports:

        worker_id = worker.get("worker_id", "Unknown")

        # Generate alerts for detected violations
        for violation in worker.get("violations", []):

            rule = SEVERITY_RULES.get(violation)

            if not rule:
                continue

            alert = {
                "alert_id": f"ALERT-{len(alerts) + 1:03d}",
                "timestamp": timestamp,
                "worker_id": worker_id,
                "violation": violation,
                "severity": rule["severity"],
                "message": rule["message"],
                "status": "OPEN"
            }

            alerts.append(alert)

        # Unknown PPE requires manual review
        unknown_ppe = [
            item for item in ["helmet", "safety_vest", "mask"]
            if worker.get(item) == "Unknown"
        ]

        if unknown_ppe:

            review_items.append({
                "worker_id": worker_id,
                "review_required_for": unknown_ppe,
                "status": "PENDING REVIEW"
            })

    return {
        "generated_at": timestamp,
        "total_alerts": len(alerts),
        "critical_alerts": sum(
            1 for a in alerts if a["severity"] == "CRITICAL"
        ),
        "high_alerts": sum(
            1 for a in alerts if a["severity"] == "HIGH"
        ),
        "medium_alerts": sum(
            1 for a in alerts if a["severity"] == "MEDIUM"
        ),
        "total_reviews": len(review_items),
        "alerts": alerts,
        "review_items": review_items
    }

# ==========================================
# DISPLAY ALERTS
# ==========================================

def display_alerts(result):

    print("\n======================================")
    print("       BUILDSURE AI")
    print("       SAFETY ALERT AGENT")
    print("======================================")

    print("\nTotal Alerts:", result["total_alerts"])
    print("Critical:", result["critical_alerts"])
    print("High:", result["high_alerts"])
    print("Medium:", result["medium_alerts"])
    print("Workers Requiring Review:", result["total_reviews"])

    print("\n---------- GENERATED ALERTS ----------")

    if not result["alerts"]:
        print("No confirmed PPE violation alerts.")
    else:
        for alert in result["alerts"]:

            print(f"\nAlert ID: {alert['alert_id']}")
            print(f"Worker: {alert['worker_id']}")
            print(f"Violation: {alert['violation']}")
            print(f"Severity: {alert['severity']}")
            print(f"Message: {alert['message']}")
            print(f"Status: {alert['status']}")

    print("\n---------- REVIEW REQUIRED ----------")

    if not result["review_items"]:
        print("No pending PPE reviews.")
    else:
        for item in result["review_items"]:
            print(
                f"Worker {item['worker_id']}: "
                f"{', '.join(item['review_required_for'])}"
            )

    print("\n======================================")

# ==========================================
# SAVE ALERT REPORT
# ==========================================

def save_alert_report(result):

    output_path = OUTPUT_DIR / "safety_alert_report.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(result, file, indent=4)

    print("\nAlert report saved successfully!")
    print("Location:", output_path.resolve())

# ==========================================
# MAIN EXECUTION
# ==========================================

if __name__ == "__main__":

    print("\nLoading Worker Safety Reports...")

    reports = load_worker_report()

    if reports is not None:

        result = generate_safety_alerts(reports)

        display_alerts(result)

        save_alert_report(result)

        print("\nSafety Alert Agent executed successfully!")