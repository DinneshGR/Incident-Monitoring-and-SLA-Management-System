
import pandas as pd

DATA_PATH = "data/processed/openstack_processed.csv"


def analyze_warnings():

    df = pd.read_csv(DATA_PATH)

    warnings = df[
        df["level"].str.upper() == "WARNING"
    ].copy()

    print("\n========== WARNING LOG ANALYSIS ==========")

    print("Total warning records:", len(warnings))

    print("\n[1] Warning distribution by component")

    print(
        warnings["component"]
        .value_counts()
        .to_string()
    )

    print("\n[2] Warning distribution by event ID")

    print(
        warnings["eventid"]
        .value_counts()
        .to_string()
    )

    print("\n[3] Warning event templates")

    print(
        warnings.groupby(
            ["eventid", "eventtemplate"]
        ).size()
        .sort_values(ascending=False)
        .to_string()
    )

    print("\n[4] Warning message samples")

    for index, row in warnings[
        ["lineid", "timestamp", "component", "content"]
    ].iterrows():

        print(
            f"\nLine ID: {row['lineid']}"
            f"\nTimestamp: {row['timestamp']}"
            f"\nComponent: {row['component']}"
            f"\nMessage: {row['content']}"
        )

    print("\n========== ANALYSIS COMPLETED ==========")


if __name__ == "__main__":
    analyze_warnings()
