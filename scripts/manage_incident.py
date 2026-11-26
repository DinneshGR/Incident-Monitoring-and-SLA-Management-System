
from incident_engine.incident_lifecycle import (
    update_incident_status
)

INCIDENT_NUMBER = input("Enter incident number: ").strip()

print("\nSelect action:")
print("1. Acknowledge")
print("2. Resolve")
print("3. Close")

choice = input("\nEnter choice: ").strip()

actions = {
    "1": "ACKNOWLEDGED",
    "2": "RESOLVED",
    "3": "CLOSED"
}

if choice not in actions:
    print("Invalid choice")
else:
    result = update_incident_status(
        INCIDENT_NUMBER,
        actions[choice]
    )

    print("\n", result)
