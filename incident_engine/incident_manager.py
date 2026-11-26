
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import text

from database.connection import engine


ACTIVE_STATUSES = (
    "OPEN",
    "ACKNOWLEDGED",
    "INVESTIGATING"
)

PRIORITY = {
    "P1": 1,
    "P2": 2,
    "P3": 3,
    "P4": 4
}


def create_or_update_incident(candidate):

    title = (
        f"{candidate['component']} - "
        f"{candidate['event_pattern']}"
    )[:255]

    description = (
        f"Detected {candidate['occurrence_count']} "
        f"matching log events in the detection window. "
        f"Latest message: {candidate['description']}"
    )

    with engine.begin() as connection:

        # Find an existing active incident for this pattern.
        existing = connection.execute(
            text("""
                SELECT incident_id, severity
                FROM incidents
                WHERE app_id = :app_id
                  AND title = :title
                  AND status IN (
                      'OPEN',
                      'ACKNOWLEDGED',
                      'INVESTIGATING'
                  )
                ORDER BY created_at DESC
                LIMIT 1
                FOR UPDATE
            """),
            {
                "app_id": candidate["app_id"],
                "title": title
            }
        ).mappings().first()

        if existing:

            incident_id = existing["incident_id"]

            old_severity = existing["severity"]
            new_severity = candidate["severity"]

            # Upgrade priority if a more severe pattern is detected.
            if PRIORITY[new_severity] < PRIORITY[old_severity]:

                connection.execute(
                    text("""
                        UPDATE incidents
                        SET severity = :severity
                        WHERE incident_id = :incident_id
                    """),
                    {
                        "severity": new_severity,
                        "incident_id": incident_id
                    }
                )

                connection.execute(
                    text("""
                        INSERT INTO incident_events (
                            incident_id,
                            event_type,
                            description,
                            performed_by
                        )
                        VALUES (
                            :incident_id,
                            'SEVERITY_CHANGED',
                            :description,
                            'Incident Detection Engine'
                        )
                    """),
                    {
                        "incident_id": incident_id,
                        "description": (
                            f"Severity upgraded from "
                            f"{old_severity} to {new_severity}"
                        )
                    }
                )

                # Update the incident's SLA policy and deadlines.
                connection.execute(
                    text("""
                        UPDATE incident_sla
                        SET
                            policy_id = (
                                SELECT policy_id
                                FROM sla_policies
                                WHERE severity = :severity
                            ),
                            response_due = (
                                CURRENT_TIMESTAMP
                                + (
                                    SELECT response_target_minutes
                                    FROM sla_policies
                                    WHERE severity = :severity
                                ) * INTERVAL '1 minute'
                            ),
                            resolution_due = (
                                CURRENT_TIMESTAMP
                                + (
                                    SELECT resolution_target_minutes
                                    FROM sla_policies
                                    WHERE severity = :severity
                                ) * INTERVAL '1 minute'
                            )
                        WHERE incident_id = :incident_id
                    """),
                    {
                        "severity": new_severity,
                        "incident_id": incident_id
                    }
                )

            # Record repeated detection.
            connection.execute(
                text("""
                    INSERT INTO incident_events (
                        incident_id,
                        event_type,
                        description,
                        performed_by
                    )
                    VALUES (
                        :incident_id,
                        'REPEATED_EVENT_DETECTED',
                        :description,
                        'Incident Detection Engine'
                    )
                """),
                {
                    "incident_id": incident_id,
                    "description": (
                        f"Detected {candidate['occurrence_count']} "
                        f"matching events. Latest log ID: "
                        f"{candidate['source_log_id']}"
                    )
                }
            )

            return {
                "action": "UPDATED_EXISTING",
                "incident_id": incident_id
            }

        # Create a new incident.
        incident_number = (
            "INC-" + datetime.now(timezone.utc).strftime("%Y%m%d")
            + "-" + uuid4().hex[:8].upper()
        )

        incident_id = connection.execute(
            text("""
                INSERT INTO incidents (
                    incident_number,
                    app_id,
                    source_log_id,
                    title,
                    description,
                    severity,
                    status
                )
                VALUES (
                    :incident_number,
                    :app_id,
                    :source_log_id,
                    :title,
                    :description,
                    :severity,
                    'OPEN'
                )
                RETURNING incident_id
            """),
            {
                "incident_number": incident_number,
                "app_id": candidate["app_id"],
                "source_log_id": candidate["source_log_id"],
                "title": title,
                "description": description,
                "severity": candidate["severity"]
            }
        ).scalar_one()

        # Create SLA deadlines.
        connection.execute(
            text("""
                INSERT INTO incident_sla (
                    incident_id,
                    policy_id,
                    response_due,
                    resolution_due
                )
                SELECT
                    :incident_id,
                    policy_id,
                    CURRENT_TIMESTAMP
                        + response_target_minutes * INTERVAL '1 minute',
                    CURRENT_TIMESTAMP
                        + resolution_target_minutes * INTERVAL '1 minute'
                FROM sla_policies
                WHERE severity = :severity
            """),
            {
                "incident_id": incident_id,
                "severity": candidate["severity"]
            }
        )

        # Create audit event.
        connection.execute(
            text("""
                INSERT INTO incident_events (
                    incident_id,
                    event_type,
                    description,
                    performed_by
                )
                VALUES (
                    :incident_id,
                    'INCIDENT_CREATED',
                    :description,
                    'Incident Detection Engine'
                )
            """),
            {
                "incident_id": incident_id,
                "description": (
                    f"Automatically created from OpenStack logs. "
                    f"Severity: {candidate['severity']}"
                )
            }
        )

    return {
        "action": "CREATED",
        "incident_id": incident_id,
        "incident_number": incident_number
    }
