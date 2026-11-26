
import pandas as pd
from sqlalchemy import text

from database.connection import engine


def get_incidents():

    query = text("""
        SELECT
            i.incident_id,
            i.incident_number,
            i.title,
            i.severity,
            i.status,
            i.created_at,
            i.acknowledged_at,
            i.resolved_at,
            i.closed_at,
            a.app_name
        FROM incidents i
        LEFT JOIN applications a
            ON i.app_id = a.app_id
        ORDER BY i.created_at DESC
    """)

    with engine.connect() as connection:
        return pd.read_sql(query, connection)


def get_sla_data():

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
        FROM incidents i
        JOIN incident_sla s
            ON i.incident_id = s.incident_id
        ORDER BY i.created_at DESC
    """)

    with engine.connect() as connection:
        return pd.read_sql(query, connection)


def get_rca_data():

    query = text("""
        SELECT
            i.incident_number,
            r.root_cause,
            r.corrective_action,
            r.preventive_action,
            r.resolution_summary,
            r.investigated_by,
            r.created_at
        FROM root_cause_reports r
        JOIN incidents i
            ON r.incident_id = i.incident_id
        ORDER BY r.created_at DESC
    """)

    with engine.connect() as connection:
        return pd.read_sql(query, connection)
