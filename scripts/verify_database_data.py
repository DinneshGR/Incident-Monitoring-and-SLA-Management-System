
from sqlalchemy import text
from database.connection import engine


def verify_data():

    queries = {
        "Total application logs":
            "SELECT COUNT(*) FROM application_logs",

        "Unique log IDs":
            "SELECT COUNT(DISTINCT line_id) FROM application_logs",

        "Total applications":
            "SELECT COUNT(*) FROM applications",

        "Total incidents":
            "SELECT COUNT(*) FROM incidents",

        "Total incident events":
            "SELECT COUNT(*) FROM incident_events",

        "Total SLA policies":
            "SELECT COUNT(*) FROM sla_policies",

        "Total SLA records":
            "SELECT COUNT(*) FROM incident_sla",

        "Root cause reports":
            "SELECT COUNT(*) FROM root_cause_reports"
    }

    print("\n========== DATABASE VERIFICATION ==========")

    with engine.connect() as connection:

        for label, query in queries.items():

            result = connection.execute(
                text(query)
            ).scalar()

            print(f"{label}: {result}")

        print("\n========== LOG SEVERITY DISTRIBUTION ==========")

        result = connection.execute(text("""
            SELECT level, COUNT(*) AS total
            FROM application_logs
            GROUP BY level
            ORDER BY total DESC
        """))

        for row in result:
            print(row.level, ":", row.total)

        print("\n========== SAMPLE LOG RECORDS ==========")

        result = connection.execute(text("""
            SELECT
                log_id,
                line_id,
                app_id,
                level,
                component,
                event_timestamp
            FROM application_logs
            ORDER BY log_id
            LIMIT 5
        """))

        for row in result:
            print(row)

    print("\n========== VERIFICATION COMPLETED ==========")


if __name__ == "__main__":
    verify_data()
