
from sqlalchemy import text
from database.connection import engine


def migrate_sla_schema():

    migration_sql = """
        ALTER TABLE public.incident_sla

        ADD COLUMN IF NOT EXISTS response_breached_at
            TIMESTAMPTZ,

        ADD COLUMN IF NOT EXISTS resolution_breached_at
            TIMESTAMPTZ,

        ADD COLUMN IF NOT EXISTS escalation_level
            INTEGER DEFAULT 0,

        ADD COLUMN IF NOT EXISTS escalated_at
            TIMESTAMPTZ;
    """

    try:
        with engine.begin() as connection:

            connection.execute(text(migration_sql))

            print("SLA database migration completed.")

            result = connection.execute(
                text("""
                    SELECT
                        column_name,
                        data_type
                    FROM information_schema.columns
                    WHERE table_schema = 'public'
                      AND table_name = 'incident_sla'
                    ORDER BY ordinal_position
                """)
            )

            print("\n========== UPDATED SLA TABLE ==========")

            for row in result.mappings():
                print(
                    f"{row['column_name']} : "
                    f"{row['data_type']}"
                )

    except Exception as error:
        print("SLA migration failed:")
        print(error)
        raise


if __name__ == "__main__":
    migrate_sla_schema()
