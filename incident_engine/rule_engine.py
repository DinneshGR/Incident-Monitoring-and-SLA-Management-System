
import pandas as pd

from sqlalchemy import text

from database.connection import engine
from incident_engine.config import DETECTION_WINDOW_MINUTES
from incident_engine.severity_classifier import classify_severity


def fetch_logs():

    query = """
        SELECT
            log_id,
            app_id,
            event_timestamp,
            level,
            component,
            content,
            event_id,
            event_template
        FROM application_logs
        WHERE event_timestamp IS NOT NULL
        ORDER BY event_timestamp
    """

    with engine.connect() as connection:
        df = pd.read_sql(
            text(query),
            connection
        )

    return df


def detect_incidents():

    # Step 1: Fetch application logs
    df = fetch_logs()

    if df.empty:
        print("No logs available for detection.")
        return []

    # Step 2: Validate timestamps
    df["event_timestamp"] = pd.to_datetime(
        df["event_timestamp"],
        errors="coerce"
    )

    df = df.dropna(subset=["event_timestamp"])

    if df.empty:
        print("No valid log timestamps found.")
        return []

    # Step 3: Determine detection window
    latest_timestamp = df["event_timestamp"].max()

    window_start = (
        latest_timestamp
        - pd.Timedelta(minutes=DETECTION_WINDOW_MINUTES)
    )

    recent_logs = df[
        df["event_timestamp"] >= window_start
    ].copy()

    if recent_logs.empty:
        print("No logs found in the detection window.")
        return []

    # Step 4: Normalize log levels
    recent_logs["level_norm"] = (
        recent_logs["level"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.upper()
    )

    recent_logs = recent_logs[
        recent_logs["level_norm"].isin(
            ["ERROR", "FATAL", "CRITICAL", "WARNING", "WARN"]
        )
    ].copy()

    if recent_logs.empty:
        print("No actionable log levels in the detection window.")
        return []

    # Step 5: Normalize component names
    recent_logs["component"] = (
        recent_logs["component"]
        .fillna("UNKNOWN_COMPONENT")
        .astype(str)
        .str.strip()
    )

    # Step 6: Build event grouping pattern
    recent_logs["event_pattern"] = (
        recent_logs["event_template"]
        .fillna("")
        .astype(str)
        .str.strip()
    )

    # Fallback to Event ID when template is missing
    missing_template = (
        recent_logs["event_pattern"] == ""
    )

    recent_logs.loc[
        missing_template,
        "event_pattern"
    ] = (
        recent_logs.loc[
            missing_template,
            "event_id"
        ]
        .fillna("UNKNOWN_EVENT")
        .astype(str)
    )

    # Step 7: Group similar events
    group_columns = [
        "app_id",
        "component",
        "event_pattern"
    ]

    grouped = (
        recent_logs
        .groupby(
            group_columns,
            dropna=False
        )
        .agg(
            occurrence_count=("log_id", "count"),
            latest_log_id=("log_id", "max"),
            latest_timestamp=("event_timestamp", "max"),
            levels=("level_norm", list),
            messages=("content", list)
        )
        .reset_index()
    )

    # Step 8: Classify incident candidates
    candidates = []

    for _, row in grouped.iterrows():

        levels = {
            str(value).strip().upper()
            for value in row["levels"]
            if pd.notna(value)
        }

        # Determine the most severe log level
        if levels.intersection({"FATAL", "CRITICAL"}):
            level = "CRITICAL"

        elif "ERROR" in levels:
            level = "ERROR"

        elif levels.intersection({"WARNING", "WARN"}):
            level = "WARNING"

        else:
            continue

        # Normalize collected messages
        message = " ".join(
            str(value)
            for value in row["messages"]
            if pd.notna(value)
        )

        # Step 9: Apply severity classification
        severity = classify_severity(
            level=level,
            message=message,
            occurrence_count=int(row["occurrence_count"])
        )

        if severity is None:
            continue

        # Step 10: Build incident candidate
        candidates.append({

            "app_id": int(row["app_id"]),

            "component": str(row["component"]),

            "event_pattern": str(row["event_pattern"]),

            "severity": severity,

            "occurrence_count": int(
                row["occurrence_count"]
            ),

            "source_log_id": int(
                row["latest_log_id"]
            ),

            "latest_timestamp": row["latest_timestamp"],

            "description": message[:2000]

        })

    return candidates


if __name__ == "__main__":

    results = detect_incidents()

    print("\n========== DETECTION REPORT ==========")

    print("Incident candidates:", len(results))

    for incident in results:
        print(incident)
