
from fastapi import APIRouter, HTTPException
from sqlalchemy import text

from database.connection import engine
from incident_engine.incident_lifecycle import (
    update_incident_status
)

router = APIRouter()


@router.get("/incidents")
def list_incidents():

    query = text("""
        SELECT
            incident_id,
            incident_number,
            title,
            severity,
            status,
            created_at
        FROM incidents
        ORDER BY created_at DESC
    """)

    with engine.connect() as connection:
        rows = connection.execute(query).mappings().all()

    return [dict(row) for row in rows]


@router.get("/incidents/{incident_id}")
def get_incident(incident_id: int):

    query = text("""
        SELECT *
        FROM incidents
        WHERE incident_id = :incident_id
    """)

    with engine.connect() as connection:
        incident = connection.execute(
            query,
            {"incident_id": incident_id}
        ).mappings().first()

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    return dict(incident)


@router.post("/incidents/{incident_number}/acknowledge")
def acknowledge_incident(incident_number: str):

    result = update_incident_status(
        incident_number,
        "ACKNOWLEDGED"
    )

    if result.startswith("SUCCESS"):
        return {
            "message": result,
            "incident_number": incident_number,
            "status": "ACKNOWLEDGED"
        }

    raise HTTPException(
        status_code=400,
        detail=result
    )


@router.post("/incidents/{incident_number}/resolve")
def resolve_incident(incident_number: str):

    result = update_incident_status(
        incident_number,
        "RESOLVED"
    )

    if result.startswith("SUCCESS"):
        return {
            "message": result,
            "incident_number": incident_number,
            "status": "RESOLVED"
        }

    raise HTTPException(
        status_code=400,
        detail=result
    )


@router.post("/incidents/{incident_number}/close")
def close_incident(incident_number: str):

    result = update_incident_status(
        incident_number,
        "CLOSED"
    )

    if result.startswith("SUCCESS"):
        return {
            "message": result,
            "incident_number": incident_number,
            "status": "CLOSED"
        }

    raise HTTPException(
        status_code=400,
        detail=result
    )


@router.get("/sla")
def list_sla_records():

    query = text("""
        SELECT
            i.incident_number,
            i.severity,
            i.status,
            s.response_due,
            s.resolution_due,
            s.response_breached,
            s.resolution_breached,
            s.escalation_level
        FROM incident_sla s
        JOIN incidents i
            ON i.incident_id = s.incident_id
        ORDER BY i.created_at DESC
    """)

    with engine.connect() as connection:
        rows = connection.execute(query).mappings().all()

    return [dict(row) for row in rows]


@router.get("/rca")
def list_rca_reports():

    query = text("""
        SELECT
            r.report_id,
            i.incident_number,
            r.root_cause,
            r.investigation_notes,
            r.corrective_action,
            r.preventive_action,
            r.resolution_summary,
            r.investigated_by,
            r.created_at
        FROM root_cause_reports r
        JOIN incidents i
            ON i.incident_id = r.incident_id
        ORDER BY r.created_at DESC
    """)

    with engine.connect() as connection:
        rows = connection.execute(query).mappings().all()

    return [dict(row) for row in rows]

@router.get("/reports/summary")
def get_report_summary():
    with engine.connect() as connection:
        result = connection.execute(text("""
            SELECT
                COUNT(*) AS total_incidents,
                COUNT(*) FILTER (
                    WHERE status = 'OPEN'
                ) AS open_incidents,
                COUNT(*) FILTER (
                    WHERE status = 'ACKNOWLEDGED'
                ) AS acknowledged_incidents,
                COUNT(*) FILTER (
                    WHERE status = 'RESOLVED'
                ) AS resolved_incidents,
                COUNT(*) FILTER (
                    WHERE status = 'CLOSED'
                ) AS closed_incidents,
                COUNT(*) FILTER (
                    WHERE severity = 'P1'
                ) AS p1_incidents,
                COUNT(*) FILTER (
                    WHERE severity = 'P2'
                ) AS p2_incidents,
                COUNT(*) FILTER (
                    WHERE severity = 'P3'
                ) AS p3_incidents,
                COUNT(*) FILTER (
                    WHERE severity = 'P4'
                ) AS p4_incidents
            FROM incidents
        """))

        return dict(result.mappings().first())


@router.get("/sla/metrics")
def get_sla_metrics():
    with engine.connect() as connection:
        result = connection.execute(text("""
            SELECT
                COUNT(*) AS total_sla_records,
                COUNT(*) FILTER (
                    WHERE response_breached = TRUE
                ) AS response_breaches,
                COUNT(*) FILTER (
                    WHERE resolution_breached = TRUE
                ) AS resolution_breaches,
                COUNT(*) FILTER (
                    WHERE response_breached = FALSE
                      AND resolution_breached = FALSE
                ) AS compliant_records,
                MAX(escalation_level) AS max_escalation_level
            FROM incident_sla
        """))

        return dict(result.mappings().first())


@router.get("/sla/compliance")
def get_sla_compliance():
    with engine.connect() as connection:
        result = connection.execute(text("""
            SELECT
                COUNT(*) AS total_records,
                COUNT(*) FILTER (
                    WHERE response_breached = FALSE
                ) AS response_compliant,
                COUNT(*) FILTER (
                    WHERE resolution_breached = FALSE
                ) AS resolution_compliant
            FROM incident_sla
        """))

        row = result.mappings().first()

        total = row["total_records"]

        return {
            "total_records": total,
            "response_compliance_percentage": (
                round(row["response_compliant"] / total * 100, 2)
                if total else 0
            ),
            "resolution_compliance_percentage": (
                round(row["resolution_compliant"] / total * 100, 2)
                if total else 0
            )
        }


@router.get("/sla/breaches")
def get_sla_breaches():
    with engine.connect() as connection:
        result = connection.execute(text("""
            SELECT
                i.incident_number,
                i.title,
                i.severity,
                i.status,
                s.response_due,
                s.resolution_due,
                s.response_breached,
                s.resolution_breached,
                s.response_breached_at,
                s.resolution_breached_at,
                s.escalation_level
            FROM incident_sla s
            JOIN incidents i
                ON i.incident_id = s.incident_id
            WHERE s.response_breached = TRUE
               OR s.resolution_breached = TRUE
            ORDER BY i.created_at DESC
        """))

        return [
            dict(row)
            for row in result.mappings().all()
        ]

