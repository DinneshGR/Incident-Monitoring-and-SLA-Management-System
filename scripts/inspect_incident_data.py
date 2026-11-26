
from sqlalchemy import text
from database.connection import engine


def inspect_incident_data():

    queries = {
        "APPLICATIONS": """
            SELECT app_id, app_name, environment, status
            FROM applications
            ORDER BY app_id
        """,

        "SLA POLICIES": """
            SELECT
                policy_id,
                severity,
                response_target_minutes,
                resolution_target_minutes
            FROM sla_policies
            ORDER BY policy_id
        """,

        "EXISTING INCIDENTS": """
            SELECT
                incident_id,
                incident_number,
                app_id,
                source_log_id,
                title,
                severity,
                status,
                created_at
            FROM incidents
            ORDER BY incident_id
        """,

        "INCIDENT SLA RECORDS": """
            SELECT *
            FROM incident_sla
            ORDER BY incident_sla_id
        """
    }

    print("\n========== INCIDENT DATABASE INSPECTION ==========")

    with engine.connect() as connection:

        for title, query in queries.items():

            print(f"\n========== {title} ==========")

            result = connection.execute(text(query))

            rows = result.mappings().all()

            if not rows:
                print("No records found.")
                continue

            for row in rows:
                print(dict(row))

    print("\n========== INSPECTION COMPLETED ==========")


if __name__ == "__main__":
    inspect_incident_data()
