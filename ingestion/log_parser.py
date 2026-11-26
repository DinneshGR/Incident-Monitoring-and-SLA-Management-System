
import pandas as pd
from pathlib import Path

INPUT_FILE = Path("D:/dinnesh files/project/application-incident-monitor/data/raw/OpenStack.log.csv")
OUTPUT_FILE = Path("data/processed/openstack_processed.csv")


def process_logs():

    # Read dataset
    df = pd.read_csv(INPUT_FILE)

    print("Original dataset shape:", df.shape)

    # Normalize column names
    df.columns = (
        df.columns
        .str.strip()
        .str.replace(r"^\\*+", "", regex=True)
        .str.replace(r"\\*+$", "", regex=True)
    )

    # Normalize column names to consistent format
    df.columns = df.columns.str.replace(
        r"[^A-Za-z0-9]+", "_", regex=True
    ).str.strip("_").str.lower()

    # Validate required columns
    required_columns = [
        "lineid",
        "logrecord",
        "date",
        "time",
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
        raise ValueError(
            f"Missing columns: {missing}. "
            f"Actual columns: {df.columns.tolist()}"
        )

    # Remove completely empty records
    df.dropna(how="all", inplace=True)

    # Create timestamp
    df["timestamp"] = pd.to_datetime(
        df["date"].astype(str) + " " +
        df["time"].astype(str),
        errors="coerce"
    )

    # Clean text fields
    text_columns = [
        "level",
        "component",
        "content",
        "eventtemplate",
        "addr"
    ]

    for col in text_columns:
        df[col] = df[col].fillna("").astype(str).str.strip()

    # Normalize severity
    df["level"] = df["level"].str.upper()

    # Convert PID
    df["pid"] = pd.to_numeric(
        df["pid"], errors="coerce"
    ).astype("Int64")

    # Remove duplicate LineIds, keeping first occurrence
    df.drop_duplicates(
        subset=["lineid"],
        keep="first",
        inplace=True
    )

    # Save processed dataset
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(OUTPUT_FILE, index=False)

    print("\n========== PROCESSING REPORT ==========")

    print("Processed records:", len(df))

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nLog severity distribution:")
    print(df["level"].value_counts())

    print("\nComponent distribution:")
    print(df["component"].value_counts().head(10))

    print("\nTop event templates:")
    print(df["eventtemplate"].value_counts().head(10))

    print("\nInvalid timestamps:", df["timestamp"].isna().sum())

    print("\nSaved to:", OUTPUT_FILE)


if __name__ == "__main__":
    process_logs()
