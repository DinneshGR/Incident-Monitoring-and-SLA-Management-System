
import pandas as pd

PATH = "D:/dinnesh files/project/application-incident-monitor/data/processed/openstack_processed.csv"

df = pd.read_csv(PATH)

df["parsed_timestamp"] = pd.to_datetime(
    df["timestamp"],
    format="ISO8601",
    errors="coerce",
    utc=True
)

invalid = df[df["parsed_timestamp"].isna()]

print("\n========== INVALID TIMESTAMP REPORT ==========")
print("Invalid timestamp count:", len(invalid))

if len(invalid) > 0:
    print("\nProblematic records:")
    print(
        invalid[
            ["lineid", "date", "time", "timestamp", "content"]
        ].to_string(index=False)
    )
else:
    print("No invalid timestamps found.")

print("\n========== REPORT COMPLETED ==========")
