
from sqlalchemy import text
from database.connection import engine

with engine.connect() as connection:

    print("\n========== SLA POLICIES ==========")

    policies = connection.execute(text("""
        SELECT
            policy_id,
            severity,
            response_target_minutes,
            resolution_target_minutes
        FROM sla_policies
        ORDER BY policy_id
    """)).mappings().all()

    for policy in policies:
        print(dict(policy))

    print("\n========== E43 SOURCE LOG ==========")

    log = connection.execute(text("""
        SELECT
            log_id,
            line_id,
            app_id,
            level,
            component,
            event_id,
            content,
            event_timestamp
        FROM application_logs
        WHERE line_id = 1297
    """)).mappings().first()

    print(dict(log) if log else "E43 source log not found")

    print("\n========== INCIDENT COUNT ==========")

    count = connection.execute(text("""
        SELECT COUNT(*) FROM incidents
    """)).scalar()

    print("Current incidents:", count)

    print("\n========== EXISTING SOURCE LOG CHECK ==========")

    if log:
        existing = connection.execute(text("""
            SELECT incident_id, incident_number, severity, status
            FROM incidents
            WHERE source_log_id = :log_id
        """), {"log_id": log["log_id"]}).mappings().all()

        print([dict(row) for row in existing])
