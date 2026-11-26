
import os
import pandas as pd
import numpy as np


RAW_PATH = "D:/dinnesh files/project/application-incident-monitor/data/raw/OpenStack.log"
OUTPUT_PATH = "data/processed/openstack_processed.csv"


def preprocess_dataset():

    print("\n========== PHASE 2: DATA PREPROCESSING ==========")

    # --------------------------------
    # 1. Check dataset
    # --------------------------------

    if not os.path.exists(RAW_PATH):
        raise FileNotFoundError(
            f"Dataset not found: {RAW_PATH}"
        )

    os.makedirs(
        os.path.dirname(OUTPUT_PATH),
        exist_ok=True
    )

    # --------------------------------
    # 2. Load dataset
    # --------------------------------

    print("\n[1] Loading raw dataset...")

    df = pd.read_csv(
        RAW_PATH,
        low_memory=False
    )

    original_shape = df.shape

    print("Original dataset shape:", original_shape)

    # --------------------------------
    # 3. Normalize column names
    # --------------------------------

    print("\n[2] Normalizing column names...")

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )

    print("Columns:", df.columns.tolist())

    # --------------------------------
    # 4. Validate required columns
    # --------------------------------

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

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # --------------------------------
    # 5. Remove duplicate records
    # --------------------------------

    print("\n[3] Removing duplicate records...")

    before_duplicates = len(df)

    df = df.drop_duplicates(
        subset=["lineid"],
        keep="first"
    )

    duplicates_removed = before_duplicates - len(df)

    print("Duplicates removed:", duplicates_removed)

    # --------------------------------
    # 6. Clean text columns
    # --------------------------------

    print("\n[4] Cleaning text columns...")

    text_columns = [
        "logrecord",
        "level",
        "component",
        "addr",
        "content",
        "eventid",
        "eventtemplate"
    ]

    for column in text_columns:

        df[column] = (
            df[column]
            .fillna("")
            .astype(str)
            .str.strip()
        )

    # --------------------------------
    # 7. Convert numeric columns
    # --------------------------------

    print("\n[5] Converting numeric columns...")

    df["lineid"] = pd.to_numeric(
        df["lineid"],
        errors="coerce"
    )

    df["pid"] = pd.to_numeric(
        df["pid"],
        errors="coerce"
    )

    # --------------------------------
    # 8. Normalize severity
    # --------------------------------

    print("\n[6] Normalizing log severity...")

    df["level"] = (
        df["level"]
        .str.upper()
        .replace("", "UNKNOWN")
    )

    # --------------------------------
    # 9. Create timestamp
    # --------------------------------

    print("\n[7] Creating timestamp...")

    timestamp_string = (
        df["date"].fillna("").astype(str).str.strip()
        + " "
        + df["time"].fillna("").astype(str).str.strip()
    )

    df["timestamp"] = pd.to_datetime(
        timestamp_string,
        format="ISO8601",
        errors="coerce",
        utc=True
    )

    invalid_timestamps = df["timestamp"].isna().sum()

    print("Invalid timestamps:", invalid_timestamps)

    # --------------------------------
    # 10. Add validation status
    # --------------------------------

    print("\n[8] Validating records...")

    df["validation_status"] = np.where(
        df["timestamp"].notna()
        & df["content"].ne("")
        & df["level"].ne("UNKNOWN"),
        "VALID",
        "REVIEW"
    )

    # --------------------------------
    # 11. Record validation reasons
    # --------------------------------

    def get_validation_reason(row):

        reasons = []

        if pd.isna(row["timestamp"]):
            reasons.append("INVALID_TIMESTAMP")

        if not row["content"]:
            reasons.append("EMPTY_CONTENT")

        if row["level"] == "UNKNOWN":
            reasons.append("UNKNOWN_LEVEL")

        return (
            "|".join(reasons)
            if reasons
            else "OK"
        )

    df["validation_reason"] = df.apply(
        get_validation_reason,
        axis=1
    )

    # --------------------------------
    # 12. Reorder columns
    # --------------------------------

    preferred_columns = [
        "lineid",
        "logrecord",
        "timestamp",
        "date",
        "time",
        "pid",
        "level",
        "component",
        "addr",
        "content",
        "eventid",
        "eventtemplate",
        "validation_status",
        "validation_reason"
    ]

    df = df[preferred_columns]

    # --------------------------------
    # 13. Export processed dataset
    # --------------------------------

    print("\n[9] Saving processed dataset...")

    df.to_csv(
        OUTPUT_PATH,
        index=False
    )

    # --------------------------------
    # 14. Final report
    # --------------------------------

    print("\n========== PREPROCESSING REPORT ==========")

    print("Original records:", original_shape[0])
    print("Processed records:", len(df))
    print("Duplicates removed:", duplicates_removed)

    print("\nValidation status:")
    print(df["validation_status"].value_counts())

    print("\nValidation reasons:")
    print(df["validation_reason"].value_counts())

    print("\nSeverity distribution:")
    print(df["level"].value_counts())

    print("\nTop components:")
    print(df["component"].value_counts().head(10))

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nProcessed dataset shape:")
    print(df.shape)

    print("\nSaved to:", OUTPUT_PATH)

    print("\n========== PHASE 2 COMPLETED ==========")


if __name__ == "__main__":
    preprocess_dataset()
