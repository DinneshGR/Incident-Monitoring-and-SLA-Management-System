
from incident_engine.pattern_detector import find_repeated_patterns
from incident_engine.severity_classifier import classify_severity
from incident_engine.incident_creator import create_incident


def run_incident_creation():

    print("\n========== INCIDENT CREATION ENGINE ==========")

    candidates = find_repeated_patterns()

    print("Detected patterns:", len(candidates))

    created = 0
    skipped = 0

    for index, candidate in enumerate(candidates, start=1):

        severity = classify_severity(
            candidate["level"],
            candidate["message"],
            candidate["occurrence_count"]
        )

        print(f"\n========== CANDIDATE {index} ==========")
        print("Component:", candidate["component"])
        print("Occurrences:", candidate["occurrence_count"])
        print("Classified severity:", severity)

        if severity is None:
            print("Action: SKIPPED - No incident threshold reached")
            skipped += 1
            continue

        result = create_incident(candidate, severity)

        print("Result:", result)

        if result.startswith("CREATED"):
            created += 1
        else:
            skipped += 1

    print("\n========== INCIDENT CREATION SUMMARY ==========")
    print("New incidents created:", created)
    print("Candidates skipped:", skipped)
    print("===============================================")


if __name__ == "__main__":
    run_incident_creation()
