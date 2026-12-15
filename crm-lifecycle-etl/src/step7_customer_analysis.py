
import pandas as pd
import os

print("CRM CUSTOMER ANALYSIS STARTED")
print("--------------------------------")


input_file = "data/processed/leads_lifecycle.csv"

df = pd.read_csv(input_file)

print("\nTOTAL LEADS:", len(df))


customers = df[
    df["lifecycle_stage"] == "Converted"
].copy()

print("\nCUSTOMER SUMMARY")
print("----------------")
print("Total converted customers:", len(customers))


conversion_rate = (len(customers) / len(df)) * 100

print("Conversion Rate:", round(conversion_rate, 2), "%")


print("\nCUSTOMERS BY COUNTRY")
print("--------------------")

country_analysis = customers["country"].value_counts(dropna=False)
print(country_analysis.to_string())


print("\nCUSTOMERS BY INDUSTRY")
print("---------------------")

industry_analysis = customers["industry"].value_counts(dropna=False)
print(industry_analysis.to_string())


print("\nCUSTOMERS BY SOURCE")
print("-------------------")

source_analysis = customers["source"].value_counts(dropna=False)
print(source_analysis.to_string())


print("\nCUSTOMERS BY COMPANY SIZE")
print("-------------------------")

size_analysis = customers["company_size"].value_counts(dropna=False)
print(size_analysis.to_string())


output_folder = "data/processed"

os.makedirs(output_folder, exist_ok=True)

output_file = os.path.join(
    output_folder,
    "converted_customers.csv"
)

customers.to_csv(output_file, index=False)


summary = pd.DataFrame({
    "Metric": [
        "Total Leads",
        "Converted Customers",
        "Conversion Rate (%)"
    ],
    "Value": [
        len(df),
        len(customers),
        round(conversion_rate, 2)
    ]
})

summary_file = os.path.join(
    output_folder,
    "customer_summary.csv"
)

summary.to_csv(summary_file, index=False)

print("\nOUTPUT FILES")
print("------------")
print("Converted customers:", output_file)
print("Customer summary:", summary_file)

print("\nCRM CUSTOMER ANALYSIS COMPLETED")
