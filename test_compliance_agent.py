
from agents.compliance_agent import ComplianceAgent


agent = ComplianceAgent()

sample_workers = [
    {
        "worker_id": 1,
        "mask": True,
        "hardhat": True,
        "safety_vest": True,
    },
    {
        "worker_id": 2,
        "mask": False,
        "hardhat": True,
        "safety_vest": True,
    },
    {
        "worker_id": 3,
        "mask": True,
        "hardhat": True,
        "safety_vest": None,
    },
]

report = agent.evaluate_site(
    sample_workers,
    site_name="Chennai North",
)

print("\nBUILD SURE AI - COMPLIANCE AGENT")
print("=" * 40)

print("Total workers:", report["total_workers"])
print("Compliant:", report["compliant_workers"])
print("Non-compliant:", report["non_compliant_workers"])
print("Needs review:", report["workers_needing_review"])
print("Compliance percentage:", report["compliance_percentage"])

for worker in report["worker_results"]:
    print("\nWorker:", worker["worker_id"])
    print("Status:", worker["compliance_status"])
    print("Risk:", worker["risk_level"])

    for violation in worker["violations"]:
        print("Violation:", violation["description"])

    for review in worker["needs_review"]:
        print("Review:", review["description"])

report_path = agent.save_report(report)

print("\nReport saved:", report_path)
