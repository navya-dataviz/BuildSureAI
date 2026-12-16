
from agents.safety_agent import SafetyAgent

# Initialize Safety Agent
agent = SafetyAgent()

# Sample worker safety information
workers = [
    {
        "worker_id": "Worker_001",
        "missing_ppe": [],
        "unsafe_behavior": False,
        "zone_violation": False
    },
    {
        "worker_id": "Worker_002",
        "missing_ppe": ["helmet", "safety_vest"],
        "unsafe_behavior": False,
        "zone_violation": False
    },
    {
        "worker_id": "Worker_003",
        "missing_ppe": ["gloves"],
        "unsafe_behavior": True,
        "zone_violation": True
    }
]

# Analyze worker safety
report = agent.analyze_site(workers)

print("\nBUILD SURE AI - SAFETY REPORT")
print("=" * 40)

for key, value in report.items():
    print(f"\n{key}: {value}")
