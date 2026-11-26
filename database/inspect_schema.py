
from sqlalchemy import inspect, text
from database.connection import engine


def inspect_database():

    print("\n========== DATABASE INSPECTION ==========")

    inspector = inspect(engine)

    with engine.connect() as connection:

        database_name = connection.execute(
            text("SELECT current_database()")
        ).scalar()

        schema_name = connection.execute(
            text("SELECT current_schema()")
        ).scalar()

        print("Database:", database_name)
        print("Schema:", schema_name)

        tables = inspector.get_table_names(schema="public")

        print("\n========== TABLES ==========")

        if not tables:
            print("No tables found.")
            return

        for table in tables:

            print(f"\nTable: {table}")

            columns = inspector.get_columns(
                table,
                schema="public"
            )

            for column in columns:
                print(
                    f"  {column['name']} : "
                    f"{column['type']}"
                )

            count_query = text(
                f'SELECT COUNT(*) FROM public."{table}"'
            )

            count = connection.execute(
                count_query
            ).scalar()

            print("  Record count:", count)

    print("\n========== INSPECTION COMPLETED ==========")


if __name__ == "__main__":
    inspect_database()
