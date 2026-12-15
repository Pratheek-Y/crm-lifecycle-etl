
import pandas as pd
import os

print("CRM LEAD LIFECYCLE CLASSIFICATION STARTED")
print("------------------------------------------")


input_file = "data/deduplicated/leads_deduplicated.csv"

df = pd.read_csv(input_file)

print("\nINPUT SUMMARY")
print("Total leads:", len(df))


lifecycle_mapping = {
    "New": "New",
    "Working": "Contacted",
    "Qualified": "Qualified",
    "Converted": "Converted",
    "Disqualified": "Disqualified",
    "Lost": "Lost"
}


df["lifecycle_stage"] = (
    df["lead_status"].map(lifecycle_mapping)
)


unknown = df[df["lifecycle_stage"].isna()]

print("\nUNKNOWN STATUS RECORDS:", len(unknown))


print("\nLIFECYCLE CLASSIFICATION RESULTS")
print("---------------------------------")

summary = (
    df["lifecycle_stage"]
    .value_counts(dropna=False)
)

print(summary.to_string())


output_folder = "data/processed"

os.makedirs(output_folder, exist_ok=True)

output_file = os.path.join(
    output_folder,
    "leads_lifecycle.csv"
)

df.to_csv(output_file, index=False)

print("\nOUTPUT FILE:", output_file)

print("\nCRM LIFECYCLE CLASSIFICATION COMPLETED")
