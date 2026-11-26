
from sqlalchemy import text

from database.connection import engine


def calculate_operational_metrics():

    query = text("""
        SELECT

            COUNT(*) AS total_incidents,

            COUNT(acknowledged_at)
                AS acknowledged_incidents,

            COUNT(resolved_at)
                AS resolved_incidents,

            ROUND(
                AVG(
                    EXTRACT(
                        EPOCH FROM (
                            acknowledged_at - created_at
                        )
                    ) / 60
                ) FILTER (
                    WHERE acknowledged_at IS NOT NULL
                )::NUMERIC,
                2
            ) AS mtta_minutes,

            ROUND(
                AVG(
                    EXTRACT(
                        EPOCH FROM (
                            resolved_at - created_at
                        )
                    ) / 60
                ) FILTER (
                    WHERE resolved_at IS NOT NULL
                )::NUMERIC,
                2
            ) AS mttr_minutes

        FROM incidents
    """)

    sla_query = text("""
        SELECT

            COUNT(*) AS total_sla_records,

            COUNT(*) FILTER (
                WHERE response_completed_at IS NOT NULL
            ) AS completed_responses,

            COUNT(*) FILTER (
                WHERE response_breached = TRUE
            ) AS response_breaches,

            COUNT(*) FILTER (
                WHERE resolution_breached = TRUE
            ) AS resolution_breaches

        FROM incident_sla
    """)

    with engine.connect() as connection:

        metrics = connection.execute(
            query
        ).mappings().first()

        sla_metrics = connection.execute(
            sla_query
        ).mappings().first()

    return {
        "incident_metrics": dict(metrics),
        "sla_metrics": dict(sla_metrics)
    }



from sqlalchemy import text

from database.connection import engine


def calculate_sla_compliance():

    query = text("""
        SELECT

            COUNT(*) AS total_incidents,

            COUNT(i.acknowledged_at)
                AS completed_responses,

            COUNT(i.resolved_at)
                AS completed_resolutions,

            COUNT(*) FILTER (
                WHERE i.acknowledged_at IS NOT NULL
                  AND i.acknowledged_at <= s.response_due
            ) AS response_sla_met,

            COUNT(*) FILTER (
                WHERE i.resolved_at IS NOT NULL
                  AND i.resolved_at <= s.resolution_due
            ) AS resolution_sla_met,

            COUNT(*) FILTER (
                WHERE i.acknowledged_at IS NULL
                  AND s.response_due < CURRENT_TIMESTAMP
                  AND i.status IN (
                      'OPEN',
                      'ACKNOWLEDGED',
                      'INVESTIGATING'
                  )
            ) AS pending_response_breaches,

            COUNT(*) FILTER (
                WHERE i.resolved_at IS NULL
                  AND s.resolution_due < CURRENT_TIMESTAMP
                  AND i.status IN (
                      'OPEN',
                      'ACKNOWLEDGED',
                      'INVESTIGATING'
                  )
            ) AS pending_resolution_breaches

        FROM incidents i

        JOIN incident_sla s
            ON i.incident_id = s.incident_id
    """)

    with engine.connect() as connection:

        result = connection.execute(
            query
        ).mappings().first()

    completed_responses = result["completed_responses"] or 0
    completed_resolutions = result["completed_resolutions"] or 0

    response_met = result["response_sla_met"] or 0
    resolution_met = result["resolution_sla_met"] or 0

    return {
        "total_incidents": result["total_incidents"],

        "response_sla": {
            "completed": completed_responses,
            "met": response_met,
            "breached": completed_responses - response_met,
            "pending_breaches": result["pending_response_breaches"],
            "compliance_percent": (
                round(response_met / completed_responses * 100, 2)
                if completed_responses else None
            )
        },

        "resolution_sla": {
            "completed": completed_resolutions,
            "met": resolution_met,
            "breached": completed_resolutions - resolution_met,
            "pending_breaches": result["pending_resolution_breaches"],
            "compliance_percent": (
                round(resolution_met / completed_resolutions * 100, 2)
                if completed_resolutions else None
            )
        }
    }
