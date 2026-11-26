
from sqlalchemy import text
from database.connection import engine

with engine.connect() as connection:

    result = connection.execute(
        text("""
            SELECT
                current_database() AS database_name,
                current_schema() AS schema_name,
                current_user AS database_user
        """)
    )

    print("\n========== PYTHON DATABASE ==========")

    print(dict(result.mappings().first()))

    result = connection.execute(
        text("""
            SELECT
                table_schema,
                table_name,
                column_name,
                data_type
            FROM information_schema.columns
            WHERE table_name = 'incident_sla'
            ORDER BY table_schema, ordinal_position
        """)
    )

    print("\n========== INCIDENT_SLA COLUMNS ==========")

    for row in result.mappings():
        print(dict(row))
