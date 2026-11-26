
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy import text

from database.connection import engine


def create_incident(candidate, severity):
    """
    Create a new incident and its SLA record.
    Existing incidents are never modified.
    """

    source_line_ids = candidate["source_line_ids"]

    if not source_line_ids:
        return "SKIPPED: No source log IDs"

    with engine.begin() as connection:

        # 1. Check whether an incident already exists
        existing_query = text("""
            SELECT
                i.incident_id,
                i.incident_number,
                i.severity,
                i.status
            FROM incidents i
            JOIN application_logs l
                ON l.log_id = i.source_log_id
            WHERE l.line_id = ANY(:line_ids)
            LIMIT 1
        """)

        existing = connection.execute(
            existing_query,
            {"line_ids": source_line_ids}
        ).mappings().first()

        if existing:
            return (
                f"SKIPPED: Existing incident "
                f"{existing['incident_number']} "
                f"({existing['severity']}, {existing['status']})"
            )

        # 2. Find a source log and its application
        log_query = text("""
            SELECT log_id, app_id
            FROM application_logs
            WHERE line_id = ANY(:line_ids)
            ORDER BY line_id
            LIMIT 1
        """)

        source_log = connection.execute(
            log_query,
            {"line_ids": source_line_ids}
        ).mappings().first()

        if not source_log:
            return "SKIPPED: Source log not found"

        # 3. Find the SLA policy for the detected severity
        policy_query = text("""
            SELECT
                policy_id,
                response_target_minutes,
                resolution_target_minutes
            FROM sla_policies
            WHERE severity = :severity
            LIMIT 1
        """)

        policy = connection.execute(
            policy_query,
            {"severity": severity}
        ).mappings().first()

        if not policy:
            return f"SKIPPED: No SLA policy configured for {severity}"

        # 4. Prepare incident details
        now = datetime.now(timezone.utc)

        incident_number = (
            f"INC-{now.strftime('%Y%m%d')}-{uuid4().hex[:8].upper()}"
        )

        title = (
            f"{candidate['component']} - "
            f"{candidate['message'][:150]}"
        )

        description = (
            f"Detected repeated log pattern.\n"
            f"Component: {candidate['component']}\n"
            f"Occurrences: {candidate['occurrence_count']}\n"
            f"First seen: {candidate['first_seen']}\n"
            f"Last seen: {candidate['last_seen']}\n"
            f"Source line IDs: {source_line_ids}"
        )

        # 5. Insert incident
        incident_query = text("""
            INSERT INTO incidents (
                incident_number,
                app_id,
                source_log_id,
                title,
                description,
                severity,
                status,
                created_at
            )
            VALUES (
                :incident_number,
                :app_id,
                :source_log_id,
                :title,
                :description,
                :severity,
                'OPEN',
                :created_at
            )
            RETURNING incident_id
        """)

        incident_id = connection.execute(
            incident_query,
            {
                "incident_number": incident_number,
                "app_id": source_log["app_id"],
                "source_log_id": source_log["log_id"],
                "title": title,
                "description": description,
                "severity": severity,
                "created_at": now
            }
        ).scalar_one()

        # 6. Calculate SLA deadlines
        response_due = now + timedelta(
            minutes=policy["response_target_minutes"]
        )

        resolution_due = now + timedelta(
            minutes=policy["resolution_target_minutes"]
        )

        # 7. Insert SLA record
        sla_query = text("""
            INSERT INTO incident_sla (
                incident_id,
                policy_id,
                response_due,
                resolution_due,
                response_breached,
                resolution_breached,
                escalation_level
            )
            VALUES (
                :incident_id,
                :policy_id,
                :response_due,
                :resolution_due,
                FALSE,
                FALSE,
                0
            )
        """)

        connection.execute(
            sla_query,
            {
                "incident_id": incident_id,
                "policy_id": policy["policy_id"],
                "response_due": response_due,
                "resolution_due": resolution_due
            }
        )

        return (
            f"CREATED: {incident_number} | "
            f"Incident ID: {incident_id} | "
            f"Severity: {severity} | "
            f"SLA record created"
        )
