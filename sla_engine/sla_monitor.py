
from datetime import datetime, timezone

from sqlalchemy import text

from database.connection import engine


def check_sla_breaches():

    print("\nChecking incident SLA deadlines...")

    results = {
        "checked": 0,
        "response_breaches": 0,
        "resolution_breaches": 0,
        "new_response_breaches": 0,
        "new_resolution_breaches": 0
    }

    query = text("""
        SELECT
            i.incident_id,
            i.incident_number,
            i.severity,
            i.status,
            i.created_at,
            i.acknowledged_at,
            i.resolved_at,

            s.response_due,
            s.resolution_due,

            s.response_breached,
            s.resolution_breached,

            s.response_breached_at,
            s.resolution_breached_at

        FROM incidents i

        JOIN incident_sla s
            ON i.incident_id = s.incident_id

        WHERE i.status IN (
            'OPEN',
            'ACKNOWLEDGED',
            'INVESTIGATING'
        )
    """)

    with engine.begin() as connection:

        incidents = connection.execute(
            query
        ).mappings().all()

        print(f"Found {len(incidents)} active incidents.")

        for incident in incidents:

            results["checked"] += 1

            now = datetime.now(timezone.utc)

            # Check response SLA deadline
            response_overdue = (
                incident["acknowledged_at"] is None
                and incident["response_due"] is not None
                and incident["response_due"] < now
            )

            # Check resolution SLA deadline
            resolution_overdue = (
                incident["resolved_at"] is None
                and incident["resolution_due"] is not None
                and incident["resolution_due"] < now
            )

            # Identify newly breached SLAs
            response_new = (
                response_overdue
                and not incident["response_breached"]
            )

            resolution_new = (
                resolution_overdue
                and not incident["resolution_breached"]
            )

            # Count currently overdue incidents
            if response_overdue:
                results["response_breaches"] += 1

            if resolution_overdue:
                results["resolution_breaches"] += 1

            # Update SLA breach information
            connection.execute(
                text("""
                    UPDATE incident_sla

                    SET
                        response_breached = CASE
                            WHEN :response_overdue
                            THEN TRUE
                            ELSE response_breached
                        END,

                        response_breached_at = CASE
                            WHEN :response_overdue
                                 AND response_breached_at IS NULL
                            THEN CURRENT_TIMESTAMP
                            ELSE response_breached_at
                        END,

                        resolution_breached = CASE
                            WHEN :resolution_overdue
                            THEN TRUE
                            ELSE resolution_breached
                        END,

                        resolution_breached_at = CASE
                            WHEN :resolution_overdue
                                 AND resolution_breached_at IS NULL
                            THEN CURRENT_TIMESTAMP
                            ELSE resolution_breached_at
                        END

                    WHERE incident_id = :incident_id
                """),
                {
                    "response_overdue": response_overdue,
                    "resolution_overdue": resolution_overdue,
                    "incident_id": incident["incident_id"]
                }
            )

            # Log new response SLA breach
            if response_new:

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
                            'RESPONSE_SLA_BREACHED',
                            :description,
                            'SLA Monitoring Engine'
                        )
                    """),
                    {
                        "incident_id": incident["incident_id"],
                        "description": (
                            f"Incident {incident['incident_number']} "
                            "response deadline exceeded."
                        )
                    }
                )

                results["new_response_breaches"] += 1

                print(
                    f"[RESPONSE BREACH] "
                    f"{incident['incident_number']}"
                )

            # Log new resolution SLA breach
            if resolution_new:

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
                            'RESOLUTION_SLA_BREACHED',
                            :description,
                            'SLA Monitoring Engine'
                        )
                    """),
                    {
                        "incident_id": incident["incident_id"],
                        "description": (
                            f"Incident {incident['incident_number']} "
                            "resolution deadline exceeded."
                        )
                    }
                )

                results["new_resolution_breaches"] += 1

                print(
                    f"[RESOLUTION BREACH] "
                    f"{incident['incident_number']}"
                )

    print("\n========== SLA MONITORING REPORT ==========")

    print(f"Incidents checked: {results['checked']}")

    print(
        f"Response breaches: "
        f"{results['response_breaches']}"
    )

    print(
        f"Resolution breaches: "
        f"{results['resolution_breaches']}"
    )

    print(
        f"New response breaches: "
        f"{results['new_response_breaches']}"
    )

    print(
        f"New resolution breaches: "
        f"{results['new_resolution_breaches']}"
    )

    print("============================================")

    return results
