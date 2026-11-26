
import pandas as pd

DATA_PATH = "data/processed/openstack_processed.csv"

def analyze_warning_patterns():

    df = pd.read_csv(DATA_PATH)

    warnings = df[
        df["level"].str.upper() == "WARNING"
    ].copy()

    warnings["content"] = (
        warnings["content"].fillna("").astype(str)
    )

    print("\n========== WARNING PATTERN ANALYSIS ==========")

    print("Total warnings:", len(warnings))

    print("\n[1] Unique warning messages:")
    print(warnings["content"].nunique())

    print("\n[2] Repeated warning messages:")

    counts = (
        warnings.groupby(
            ["component", "eventid", "eventtemplate", "content"],
            dropna=False
        )
        .size()
        .reset_index(name="occurrences")
        .sort_values("occurrences", ascending=False)
    )

    print(counts.to_string(index=False))

    print("\n[3] Warning timeline:")

    warnings["timestamp"] = pd.to_datetime(
        warnings["timestamp"],
        format="ISO8601",
        errors="coerce",
        utc=True
    )

    print(
        warnings[
            ["lineid", "timestamp", "component", "content"]
        ].sort_values("timestamp").to_string(index=False)
    )

    print("\n========== ANALYSIS COMPLETED ==========")


if __name__ == "__main__":
    analyze_warning_patterns()
