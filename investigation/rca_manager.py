
from sqlalchemy import text
from database.connection import engine


def create_rca_report(
    incident_number,
    root_cause,
    investigation_notes,
    corrective_action,
    preventive_action,
    resolution_summary,
    investigated_by
):
    with engine.begin() as connection:

        # Find the incident
        incident_query = text("""
            SELECT incident_id, incident_number, status
            FROM incidents
            WHERE incident_number = :incident_number
            FOR UPDATE
        """)

        incident = connection.execute(
            incident_query,
            {"incident_number": incident_number}
        ).mappings().first()

        if not incident:
            return "ERROR: Incident not found"

        # Prevent duplicate RCA reports for the same incident
        duplicate_query = text("""
            SELECT report_id
            FROM root_cause_reports
            WHERE incident_id = :incident_id
            LIMIT 1
        """)

        existing_report = connection.execute(
            duplicate_query,
            {"incident_id": incident["incident_id"]}
        ).mappings().first()

        if existing_report:
            return (
                f"SKIPPED: RCA report already exists. "
                f"Report ID: {existing_report['report_id']}"
            )

        # Insert RCA report
        insert_query = text("""
            INSERT INTO root_cause_reports (
                incident_id,
                root_cause,
                investigation_notes,
                corrective_action,
                preventive_action,
                resolution_summary,
                investigated_by,
                created_at
            )
            VALUES (
                :incident_id,
                :root_cause,
                :investigation_notes,
                :corrective_action,
                :preventive_action,
                :resolution_summary,
                :investigated_by,
                CURRENT_TIMESTAMP
            )
            RETURNING report_id
        """)

        report_id = connection.execute(
            insert_query,
            {
                "incident_id": incident["incident_id"],
                "root_cause": root_cause,
                "investigation_notes": investigation_notes,
                "corrective_action": corrective_action,
                "preventive_action": preventive_action,
                "resolution_summary": resolution_summary,
                "investigated_by": investigated_by
            }
        ).scalar_one()

        return (
            f"SUCCESS: RCA report created. "
            f"Report ID: {report_id}"
        )
