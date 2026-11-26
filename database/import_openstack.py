
import pandas as pd

from sqlalchemy import text
from database.connection import engine

FILE_PATH = (
    "D:/dinnesh files/project/application-incident-monitor/data/processed/openstack_processed.csv"
)

BATCH_SIZE = 5000


def clean_value(value):
    """Convert pandas missing values to Python None."""

    if pd.isna(value):
        return None

    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()

    return value


def import_logs():

    print("Reading processed OpenStack dataset...")

    df = pd.read_csv(FILE_PATH)

    # Normalize column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
    )

    required_columns = [
        "lineid",
        "logrecord",
        "timestamp",
        "pid",
        "level",
        "component",
        "addr",
        "content",
        "eventid",
        "eventtemplate"
    ]

    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    # Convert data types
    df["timestamp"] = pd.to_datetime(
        df["timestamp"], errors="coerce"
    )

    df["lineid"] = pd.to_numeric(
        df["lineid"], errors="coerce"
    )

    df["pid"] = pd.to_numeric(
        df["pid"], errors="coerce"
    )

    # Remove rows without valid unique identifiers
    df = df.dropna(subset=["lineid"])

    df = df.drop_duplicates(
        subset=["lineid"],
        keep="first"
    )

    # Prepare unique application components
    components = (
        df["component"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    components = components[components != ""].unique()

    print("Unique components:", len(components))

    # Database transaction
    with engine.begin() as connection:

        # Insert applications
        for component in components:

            connection.execute(
                text("""
                    INSERT INTO applications (app_name)
                    VALUES (:app_name)
                    ON CONFLICT (app_name) DO NOTHING
                """),
                {"app_name": component}
            )

        # Retrieve application IDs
        application_map = dict(
            connection.execute(
                text("""
                    SELECT app_name, app_id
                    FROM applications
                """)
            ).fetchall()
        )

        # Prepare log insert statement
        insert_query = text("""
            INSERT INTO application_logs (
                line_id,
                app_id,
                log_record,
                event_timestamp,
                pid,
                level,
                component,
                addr,
                content,
                event_id,
                event_template,
                source
            )
            VALUES (
                :line_id,
                :app_id,
                :log_record,
                :event_timestamp,
                :pid,
                :level,
                :component,
                :addr,
                :content,
                :event_id,
                :event_template,
                'OpenStack'
            )
            ON CONFLICT (line_id) DO NOTHING
        """)

        total_inserted = 0

        # Batch insertion
        for start in range(0, len(df), BATCH_SIZE):

            batch = df.iloc[
                start:start + BATCH_SIZE
            ]

            records = []

            for _, row in batch.iterrows():

                component = clean_value(
                    row["component"]
                )

                app_id = application_map.get(
                    str(component).strip()
                )

                if app_id is None:
                    continue

                records.append({
                    "line_id": int(row["lineid"]),
                    "app_id": app_id,
                    "log_record": clean_value(
                        row["logrecord"]
                    ),
                    "event_timestamp": clean_value(
                        row["timestamp"]
                    ),
                    "pid": (
                        int(row["pid"])
                        if pd.notna(row["pid"])
                        else None
                    ),
                    "level": clean_value(row["level"]),
                    "component": component,
                    "addr": clean_value(row["addr"]),
                    "content": clean_value(row["content"]),
                    "event_id": clean_value(row["eventid"]),
                    "event_template": clean_value(
                        row["eventtemplate"]
                    )
                })

            if records:
                result = connection.execute(
                    insert_query,
                    records
                )

                total_inserted += result.rowcount

            print(
                f"Processed {min(start + BATCH_SIZE, len(df))}"
                f" / {len(df)} records"
            )

    print("\n========== IMPORT SUMMARY ==========")
    print("CSV records:", len(df))
    print("Unique components:", len(components))
    print("New records inserted:", total_inserted)
    print("Import completed successfully!")


if __name__ == "__main__":
    import_logs()
