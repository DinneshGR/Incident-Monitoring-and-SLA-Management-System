
from sqlalchemy import text
from database.connection import engine


def inspect_lifecycle_schema():

    tables = ["incidents", "root_cause_reports"]

    with engine.connect() as connection:

        for table in tables:

            print(f"\n========== {table.upper()} ==========")

            query = text("""
                SELECT
                    column_name,
                    data_type,
                    is_nullable
                FROM information_schema.columns
                WHERE table_name = :table_name
                  AND table_schema = 'public'
                ORDER BY ordinal_position
            """)

            result = connection.execute(
                query,
                {"table_name": table}
            )

            for row in result.mappings():
                print(
                    row["column_name"],
                    "|",
                    row["data_type"],
                    "| Nullable:",
                    row["is_nullable"]
                )


if __name__ == "__main__":
    inspect_lifecycle_schema()
