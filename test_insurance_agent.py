
import json
from pathlib import Path

from agents.insurance_agent import InsuranceAgent


# Load the latest Compliance Agent report.
report_files = sorted(
    Path("reports").glob("compliance_report_*.json"),
    key=lambda file: file.stat().st_mtime,
    reverse=True
)

if not report_files:
    raise FileNotFoundError(
        "No compliance report found. Run the compliance test first."
    )

with report_files[0].open("r", encoding="utf-8") as file:
    compliance_report = json.load(file)


# Initialize Insurance Agent.
agent = InsuranceAgent()

assessment = agent.assess_site(
    compliance_report=compliance_report
)

# Display assessment.
print("\nBUILDSURE AI - INSURANCE AGENT")
print("=" * 45)

print("Site:", assessment["site_name"])
print("Workers Assessed:", assessment["total_workers_assessed"])
print("Insurance Risk Score:", assessment["insurance_risk_score"])
print("Insurance Risk Category:", assessment["insurance_risk_category"])

print("\nRISK FACTORS")

for factor in assessment["risk_factors"]:
    print("-", factor["factor"], "| Severity:", factor["severity"])

print("\nRECOMMENDED ACTIONS")

for action in assessment["recommended_actions"]:
    print("-", action)

# Save assessment.
saved_path = agent.save_assessment(assessment)

print("\nAssessment saved:", saved_path)
