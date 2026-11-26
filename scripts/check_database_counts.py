
from sqlalchemy import text
from database.connection import engine

queries = {
    "Applications": "SELECT COUNT(*) FROM applications",
    "Application logs": "SELECT COUNT(*) FROM application_logs",
    "Incidents": "SELECT COUNT(*) FROM incidents",
    "Incident events": "SELECT COUNT(*) FROM incident_events",
    "SLA records": "SELECT COUNT(*) FROM incident_sla",
    "RCA reports": "SELECT COUNT(*) FROM root_cause_reports"
}

print("\n========== DATABASE RECORD COUNTS ==========\n")

try:
    with engine.connect() as connection:
        for table_name, query in queries.items():
            count = connection.execute(text(query)).scalar()
            print(f"{table_name:<25}: {count}")

    print("\nDatabase verification completed.")

except Exception as error:
    print("\nDatabase verification failed:")
    print(error)
