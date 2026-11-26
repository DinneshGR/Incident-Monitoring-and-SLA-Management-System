
from sqlalchemy import text
from database.connection import engine


def find_existing_incidents(source_line_ids):

    if not source_line_ids:
        return []

    query = text("""
        SELECT
            i.incident_id,
            i.incident_number,
            i.app_id,
            i.source_log_id,
            i.title,
            i.severity,
            i.status
        FROM incidents i
        JOIN application_logs l
            ON l.log_id = i.source_log_id
        WHERE l.line_id = ANY(:line_ids)
        ORDER BY i.created_at DESC
    """)

    with engine.connect() as connection:

        result = connection.execute(
            query,
            {"line_ids": source_line_ids}
        )

        return [dict(row) for row in result.mappings().all()]
