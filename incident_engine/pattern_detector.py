
import pandas as pd

DATA_PATH = (
    "D:/dinnesh files/project/application-incident-monitor/"
    "data/processed/openstack_processed.csv"
)

OCCURRENCE_THRESHOLD = 5
WINDOW_MINUTES = 5

# Recognized warning templates that can qualify as isolated incidents.
ISOLATED_WARNING_PATTERNS = {
    "E43": {
        "minimum_occurrences": 1,
        "description": "Instance power-state mismatch"
    }
}


def find_repeated_patterns():

    df = pd.read_csv(DATA_PATH)

    df["level"] = df["level"].fillna("").astype(str).str.upper()
    df["content"] = df["content"].fillna("").astype(str)
    df["component"] = df["component"].fillna("UNKNOWN").astype(str)
    df["eventtemplate"] = (
        df["eventtemplate"].fillna("UNKNOWN").astype(str)
    )
    df["eventid"] = df["eventid"].fillna("").astype(str)

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        format="ISO8601",
        errors="coerce",
        utc=True
    )

    warnings = df[
        (df["level"] == "WARNING")
        & df["timestamp"].notna()
    ].copy()

    warnings = warnings.sort_values("timestamp")

    candidates = []

    grouped = warnings.groupby(
        ["component", "eventid", "eventtemplate"],
        dropna=False
    )

    for (component, eventid, template), group in grouped:

        group = group.sort_values("timestamp").reset_index(drop=True)

        occurrence_count = len(group)

        # Find a qualifying repeated-warning window.
        qualifying_window = None

        if occurrence_count >= OCCURRENCE_THRESHOLD:

            timestamps = group["timestamp"]

            for start in range(occurrence_count):

                end = start + OCCURRENCE_THRESHOLD - 1

                if end >= occurrence_count:
                    break

                duration = (
                    timestamps.iloc[end] - timestamps.iloc[start]
                )

                if duration <= pd.Timedelta(minutes=WINDOW_MINUTES):

                    qualifying_window = group.iloc[start:end + 1]
                    break

        # Determine whether this is an eligible isolated warning.
        isolated_rule = ISOLATED_WARNING_PATTERNS.get(eventid)

        is_repeated = qualifying_window is not None

        is_isolated_candidate = (
            isolated_rule is not None
            and occurrence_count >= isolated_rule["minimum_occurrences"]
        )

        if not is_repeated and not is_isolated_candidate:
            continue

        if is_repeated:
            detection_type = "REPEATED_WARNING"
            trigger_start = qualifying_window.iloc[0]["timestamp"]
            trigger_end = qualifying_window.iloc[-1]["timestamp"]

        else:
            detection_type = "ISOLATED_WARNING"
            trigger_start = group.iloc[0]["timestamp"]
            trigger_end = group.iloc[-1]["timestamp"]

        candidates.append({
            "component": component,
            "eventid": eventid,
            "eventtemplate": template,
            "message": group.iloc[0]["content"],
            "level": "WARNING",
            "occurrence_count": occurrence_count,
            "detection_type": detection_type,
            "first_seen": group.iloc[0]["timestamp"],
            "last_seen": group.iloc[-1]["timestamp"],
            "trigger_window_start": trigger_start,
            "trigger_window_end": trigger_end,
            "source_line_ids": group["lineid"].astype(int).tolist(),
            "source_count": occurrence_count
        })

    return candidates


if __name__ == "__main__":

    results = find_repeated_patterns()

    print("\n========== PATTERN DETECTION REPORT ==========")
    print("Candidate patterns:", len(results))

    for candidate in results:

        print("\nComponent:", candidate["component"])
        print("Event ID:", candidate["eventid"])
        print("Detection type:", candidate["detection_type"])
        print("Message:", candidate["message"])
        print("Occurrences:", candidate["occurrence_count"])
        print("First seen:", candidate["first_seen"])
        print("Last seen:", candidate["last_seen"])
        print("Trigger start:", candidate["trigger_window_start"])
        print("Trigger end:", candidate["trigger_window_end"])
        print("Source line IDs:", candidate["source_line_ids"])
