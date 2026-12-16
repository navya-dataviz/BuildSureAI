
import json
from pathlib import Path

from agents.regulatory_validator import RegulatoryValidator


# Find the latest compliance report.
files = sorted(
    Path("reports").glob("compliance_report_*.json"),
    key=lambda f: f.stat().st_mtime,
    reverse=True
)

if not files:
    raise FileNotFoundError(
        "Run test_compliance_agent.py first."
    )

with files[0].open("r", encoding="utf-8") as file:
    compliance_report = json.load(file)


# Run regulatory validation.
validator = RegulatoryValidator()

report = validator.validate(compliance_report)

print("\nBUILDSURE AI - REGULATORY VALIDATION")
print("=" * 45)

print("Site:", report["site_name"])
print("Overall Status:", report["overall_status"])
print("Total Rules:", report["total_rules"])
print("Passed Rules:", report["passed_rules"])
print("Failed Rules:", report["failed_rules"])
print("Rules Needing Review:", report["rules_needing_review"])

print("\nRULE-BY-RULE RESULTS")

for rule in report["rule_results"]:
    print("\nRule:", rule["rule_id"], "-", rule["rule_name"])
    print("Status:", rule["status"])
    print("Passed Workers:", rule["passed_count"])
    print("Failed Workers:", rule["failed_count"])
    print("Needs Review:", rule["review_count"])

report_path = validator.save_report(report)

print("\nRegulatory report saved:", report_path)
