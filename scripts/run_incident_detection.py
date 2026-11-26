
from incident_engine.pattern_detector import find_repeated_patterns
from incident_engine.severity_classifier import classify_severity
from incident_engine.incident_correlator import find_existing_incidents


def run_detection():

    print("\n========== INCIDENT DETECTION ENGINE ==========")
    print("Mode: DRY RUN (No database modifications)")

    candidates = find_repeated_patterns()

    print("\nDetected patterns:", len(candidates))

    for index, candidate in enumerate(candidates, start=1):

        severity = classify_severity(
            level=candidate["level"],
            message=candidate["message"],
            occurrence_count=candidate["occurrence_count"],
            eventid=candidate["eventid"],
            detection_type=candidate["detection_type"]
        )

        existing = find_existing_incidents(
            candidate["source_line_ids"]
        )

        print(f"\n========== CANDIDATE {index} ==========")

        print("Component:", candidate["component"])
        print("Event ID:", candidate["eventid"])
        print("Detection type:", candidate["detection_type"])
        print("Message:", candidate["message"])
        print("Occurrences:", candidate["occurrence_count"])
        print("Severity:", severity)
        print("First seen:", candidate["first_seen"])
        print("Last seen:", candidate["last_seen"])

        print("\nExisting incident matches:", len(existing))

        if existing:

            for incident in existing:

                print("Incident number:", incident["incident_number"])
                print("Incident ID:", incident["incident_id"])
                print("Existing severity:", incident["severity"])
                print("Existing status:", incident["status"])
                print("Source log ID:", incident["source_log_id"])

                if incident["severity"] != severity:
                    print(
                        "WARNING: Severity mismatch. "
                        "Existing incident will NOT be modified."
                    )

            print("Action: CORRELATE WITH EXISTING INCIDENT")

        else:

            print("Action: NEW INCIDENT CANDIDATE")
            print("No database write performed.")

    print("\n========== DRY RUN COMPLETED ==========")


if __name__ == "__main__":
    run_detection()
