
from incident_engine.rule_engine import detect_incidents
from incident_engine.incident_manager import (
    create_or_update_incident
)


def main():

    print("=" * 55)
    print(" APPLICATION INCIDENT DETECTION ENGINE")
    print("=" * 55)

    candidates = detect_incidents()

    print("\nDetected candidates:", len(candidates))

    created = 0
    updated = 0

    for candidate in candidates:

        result = create_or_update_incident(candidate)

        print("\nIncident processing result:")
        print(result)

        if result["action"] == "CREATED":
            created += 1

        elif result["action"] == "UPDATED_EXISTING":
            updated += 1

    print("\n========== FINAL REPORT ==========")
    print("Candidates:", len(candidates))
    print("New incidents:", created)
    print("Existing incidents updated:", updated)
    print("Detection process completed.")


if __name__ == "__main__":
    main()
