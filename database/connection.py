
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

load_dotenv()

database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME")
)

engine = create_engine(
    database_url,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
    echo=False
)


def test_connection():

    try:
        with engine.connect() as connection:

            # Check database information
            result = connection.exec_driver_sql("""
                SELECT
                    current_database(),
                    current_schema(),
                    current_user;
            """)

            print("\nDatabase Information:")
            print(result.fetchone())

            # Test PostgreSQL version
            result = connection.exec_driver_sql(
                "SELECT version();"
            )

            print("\nPostgreSQL connected successfully!")
            print(result.scalar())

    except Exception as error:
        print("\nDatabase connection failed!")
        print(error)

    finally:
        engine.dispose()


if __name__ == "__main__":
    test_connection()
