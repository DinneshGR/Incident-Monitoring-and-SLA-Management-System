
from investigation.rca_manager import create_rca_report


def main():

    print("\n========== RCA REPORT CREATION ==========")

    incident_number = input(
        "Enter incident number: "
    ).strip()

    investigated_by = input(
        "Investigator name: "
    ).strip()

    print("\nEnter investigation details:")

    root_cause = input(
        "Root cause: "
    ).strip()

    investigation_notes = input(
        "Investigation findings: "
    ).strip()

    corrective_action = input(
        "Corrective action: "
    ).strip()

    preventive_action = input(
        "Preventive action: "
    ).strip()

    resolution_summary = input(
        "Resolution summary: "
    ).strip()

    required_fields = {
        "Incident number": incident_number,
        "Investigator": investigated_by,
        "Root cause": root_cause,
        "Investigation findings": investigation_notes,
        "Corrective action": corrective_action,
        "Preventive action": preventive_action,
        "Resolution summary": resolution_summary
    }

    missing = [
        field
        for field, value in required_fields.items()
        if not value
    ]

    if missing:
        print("\nERROR: Required fields are missing:")
        for field in missing:
            print("-", field)
        return

    result = create_rca_report(
        incident_number=incident_number,
        root_cause=root_cause,
        investigation_notes=investigation_notes,
        corrective_action=corrective_action,
        preventive_action=preventive_action,
        resolution_summary=resolution_summary,
        investigated_by=investigated_by
    )

    print("\n", result)
    print("\n========== RCA PROCESS COMPLETED ==========")


if __name__ == "__main__":
    main()
