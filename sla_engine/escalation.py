
from sqlalchemy import text

from database.connection import engine


def process_escalations():

    print("\nChecking incident escalations...")

    escalated_count = 0

    with engine.begin() as connection:

        # Fetch incidents with active SLA breaches
        incidents = connection.execute(
            text("""
                SELECT
                    i.incident_id,
                    i.incident_number,
                    i.severity,
                    i.status,
                    i.acknowledged_at,
                    i.resolved_at,

                    s.response_breached,
                    s.resolution_breached,
                    s.response_breached_at,
                    s.resolution_breached_at,
                    s.escalation_level

                FROM incidents i

                JOIN incident_sla s
                    ON i.incident_id = s.incident_id

                WHERE i.status IN (
                    'OPEN',
                    'ACKNOWLEDGED',
                    'INVESTIGATING'
                )

                AND (
                    (
                        s.response_breached = TRUE
                        AND i.acknowledged_at IS NULL
                    )
                    OR
                    (
                        s.resolution_breached = TRUE
                        AND i.resolved_at IS NULL
                    )
                )
            """)
        ).mappings().all()

        print(f"Found {len(incidents)} incidents with active breaches.")

        for incident in incidents:

            breach_times = []

            # Collect response breach timestamp
            if (
                incident["response_breached"]
                and incident["response_breached_at"] is not None
                and incident["acknowledged_at"] is None
            ):
                breach_times.append(
                    incident["response_breached_at"]
                )

            # Collect resolution breach timestamp
            if (
                incident["resolution_breached"]
                and incident["resolution_breached_at"] is not None
                and incident["resolved_at"] is None
            ):
                breach_times.append(
                    incident["resolution_breached_at"]
                )

            if not breach_times:
                continue

            # Calculate age from earliest active breach
            first_breach = min(breach_times)

            age_query = connection.execute(
                text("""
                    SELECT EXTRACT(
                        EPOCH FROM (
                            CURRENT_TIMESTAMP - :first_breach
                        )
                    ) / 60
                """),
                {"first_breach": first_breach}
            ).scalar()

            minutes_overdue = max(
                0,
                float(age_query or 0)
            )

            # Determine escalation level
            if minutes_overdue >= 30:
                new_level = 3

            elif minutes_overdue >= 15:
                new_level = 2

            else:
                new_level = 1

            current_level = incident["escalation_level"] or 0

            # Avoid duplicate or downward escalation
            if new_level <= current_level:
                continue

            # Update SLA escalation level
            connection.execute(
                text("""
                    UPDATE incident_sla
                    SET
                        escalation_level = :new_level,
                        escalated_at = CURRENT_TIMESTAMP

                    WHERE incident_id = :incident_id
                """),
                {
                    "new_level": new_level,
                    "incident_id": incident["incident_id"]
                }
            )

            # Record escalation event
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
                        :event_type,
                        :description,
                        'SLA Escalation Engine'
                    )
                """),
                {
                    "incident_id": incident["incident_id"],
                    "event_type": f"ESCALATION_LEVEL_{new_level}",
                    "description": (
                        f"Incident {incident['incident_number']} "
                        f"escalated to level {new_level}. "
                        f"Overdue by {minutes_overdue:.1f} minutes."
                    )
                }
            )

            print(
                f"{incident['incident_number']} "
                f"escalated to level {new_level}"
            )

            escalated_count += 1

    print(
        f"\nEscalation processing completed. "
        f"Total escalations: {escalated_count}"
    )

    return escalated_count
