
import os
import pandas as pd


DATA_PATH = "D:/dinnesh files/project/application-incident-monitor/data/processed/openstack_processed.csv"


def validate_dataset():

    print("\n========== DATA VALIDATION REPORT ==========")

    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"Processed dataset not found: {DATA_PATH}"
        )

    df = pd.read_csv(
        DATA_PATH,
        low_memory=False
    )

    # 1. Shape
    print("\n[1] Dataset shape:")
    print(df.shape)

    # 2. Columns
    print("\n[2] Columns:")
    print(df.columns.tolist())

    # 3. Missing values
    print("\n[3] Missing values:")
    print(df.isnull().sum())

    # 4. Validation status
    print("\n[4] Validation status:")
    print(df["validation_status"].value_counts())

    # 5. Validation reasons
    print("\n[5] Validation reasons:")
    print(df["validation_reason"].value_counts())

    # 6. Timestamp validation
    print("\n[6] Timestamp validation:")

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        format="ISO8601",
        errors="coerce",
        utc=True
    )

    print(
        "Valid timestamps:",
        df["timestamp"].notna().sum()
    )

    print(
        "Invalid timestamps:",
        df["timestamp"].isna().sum()
    )

    # 7. Severity distribution
    print("\n[7] Severity distribution:")
    print(df["level"].value_counts())

    # 8. Component distribution
    print("\n[8] Top components:")
    print(df["component"].value_counts().head(10))

    # 9. Duplicate IDs
    print("\n[9] Duplicate line IDs:")
    print(df["lineid"].duplicated().sum())

    # 10. Event templates
    print("\n[10] Unique event templates:")
    print(df["eventtemplate"].nunique())

    # 11. Sample records
    print("\n[11] Sample records:")
    print(df.head(5).to_string(index=False))

    # 12. Quality summary
    print("\n========== QUALITY SUMMARY ==========")

    total_records = len(df)

    valid_records = (
        df["validation_status"] == "VALID"
    ).sum()

    review_records = (
        df["validation_status"] == "REVIEW"
    ).sum()

    print("Total records:", total_records)
    print("Valid records:", valid_records)
    print("Records requiring review:", review_records)

    if total_records:
        print(
            "Valid record percentage:",
            round(valid_records / total_records * 100, 2),
            "%"
        )

    print("\n========== VALIDATION COMPLETED ==========")


if __name__ == "__main__":
    validate_dataset()
