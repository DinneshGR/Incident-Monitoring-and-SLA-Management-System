
import os
import pandas as pd

DATA_PATH = "D:/dinnesh files/project/application-incident-monitor/data/raw/OpenStack.log"


def inspect_dataset():

    print("\n========== PHASE 1: DATASET INSPECTION ==========")

    # 1. Check file existence
    if not os.path.exists(DATA_PATH):
        print("ERROR: Dataset file not found.")
        print("Expected path:", DATA_PATH)
        return

    print("\n[1] Dataset file found.")
    print("File:", DATA_PATH)

    # 2. File size
    file_size = os.path.getsize(DATA_PATH)

    print("\n[2] File size:")
    print(f"{file_size / (1024 * 1024):.2f} MB")

    # 3. Read dataset
    print("\n[3] Loading dataset...")

    try:
        df = pd.read_csv(
            DATA_PATH,
            low_memory=False
        )

    except Exception as error:
        print("Dataset loading failed:", error)
        return

    # 4. Dataset shape
    print("\n[4] Dataset shape:")
    print(df.shape)

    # 5. Columns
    print("\n[5] Dataset columns:")
    print(df.columns.tolist())

    # 6. Data types
    print("\n[6] Data types:")
    print(df.dtypes)

    # 7. First five records
    print("\n[7] First five records:")
    print(df.head())

    # 8. Missing values
    print("\n[8] Missing values:")
    print(df.isnull().sum())

    # 9. Duplicate records
    print("\n[9] Duplicate records:")
    print(df.duplicated().sum())

    # 10. Log severity
    if "Level" in df.columns:
        print("\n[10] Log severity distribution:")
        print(df["Level"].value_counts(dropna=False))

    elif "level" in df.columns:
        print("\n[10] Log severity distribution:")
        print(df["level"].value_counts(dropna=False))

    # 11. Components
    if "Component" in df.columns:
        print("\n[11] Top 10 components:")
        print(df["Component"].value_counts().head(10))

    elif "component" in df.columns:
        print("\n[11] Top 10 components:")
        print(df["component"].value_counts().head(10))

    # 12. Event templates
    if "EventTemplate" in df.columns:
        print("\n[12] Event template count:")
        print(df["EventTemplate"].nunique())

    elif "eventtemplate" in df.columns:
        print("\n[12] Event template count:")
        print(df["eventtemplate"].nunique())

    print("\n========== PHASE 1 COMPLETED ==========")


if __name__ == "__main__":
    inspect_dataset()
