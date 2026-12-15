
import pandas as pd
import os



BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

PROCESSED_DIR = os.path.join(
    BASE_DIR, "data", "processed"
)

OUTPUT_DIR = os.path.join(
    BASE_DIR, "data", "deduplicated"
)

REPORT_DIR = os.path.join(
    BASE_DIR, "data", "deduplication_reports"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)




files = {
    "leads": {
        "file": "leads_clean.csv",
        "id_candidates": ["lead_id", "id"],
        "foreign_key": None
    },

    "activities": {
        "file": "activities_clean.csv",
        "id_candidates": ["activity_id", "id"],
        "foreign_key": ["lead_id"]
    },

    "opportunities": {
        "file": "opportunities_clean.csv",
        "id_candidates": [
            "opportunity_id",
            "opportunityid",
            "opp_id",
            "id"
        ],
        "foreign_key": ["lead_id"]
    },

    "orders": {
        "file": "orders_clean.csv",
        "id_candidates": ["order_id", "id"],
        "foreign_key": ["lead_id"]
    },

    "tickets": {
        "file": "tickets_clean.csv",
        "id_candidates": ["ticket_id", "id"],
        "foreign_key": ["lead_id"]
    }
}




def find_column(df, candidates):

    column_map = {
        col.strip().lower(): col
        for col in df.columns
    }

    for candidate in candidates:

        if candidate.lower() in column_map:
            return column_map[candidate.lower()]

    return None




data = {}

for name, config in files.items():

    path = os.path.join(
        PROCESSED_DIR,
        config["file"]
    )

    if not os.path.exists(path):

        raise FileNotFoundError(
            f"File not found: {path}"
        )

    df = pd.read_csv(path, dtype=str)

    df.columns = df.columns.str.strip()

    data[name] = df




lead_df = data["leads"]

lead_id_column = find_column(
    lead_df,
    ["lead_id", "id"]
)

if lead_id_column is None:

    raise ValueError(
        "Lead ID column not found."
    )

valid_lead_ids = set(
    lead_df[lead_id_column]
    .dropna()
    .astype(str)
    .str.strip()
)

print("CRM DATA DEDUPLICATION STARTED")
print("--------------------------------")




summary = []

for name, config in files.items():

    df = data[name].copy()

    original_count = len(df)

    print(f"\n{name.upper()}")
    print("--------------------------------")

    print("Original records:", original_count)

 

    id_column = find_column(
        df,
        config["id_candidates"]
    )

    duplicate_count = 0

    if id_column is not None:

        missing_id = (
            df[id_column].isna()
            | df[id_column].str.strip().eq("")
        )

        duplicate_mask = (
            ~missing_id
            & df[id_column].duplicated(keep="first")
        )

        duplicate_df = df[duplicate_mask].copy()

        duplicate_count = len(duplicate_df)

      

        if duplicate_count > 0:

            duplicate_df["issue"] = "DUPLICATE_ID"

            duplicate_df.to_csv(
                os.path.join(
                    REPORT_DIR,
                    f"{name}_duplicates_removed.csv"
                ),
                index=False
            )

        

        df = df.drop_duplicates(
            subset=[id_column],
            keep="first"
        )

        print("ID column:", id_column)

    else:

        print("WARNING: ID column not identified.")
        print("Available columns:", list(df.columns))

        # Preserve dataset without ID-based deletion

    print("Duplicate records removed:", duplicate_count)

   

    orphan_count = 0
    missing_reference_count = 0

    foreign_candidates = config["foreign_key"]

    if foreign_candidates:

        foreign_column = find_column(
            df,
            foreign_candidates
        )

        if foreign_column is None:

            print("WARNING: Lead reference column not found.")

        else:

            references = (
                df[foreign_column]
                .fillna("")
                .astype(str)
                .str.strip()
            )

            missing_reference = references.eq("")

            orphan_mask = (
                ~missing_reference
                & ~references.isin(valid_lead_ids)
            )

            orphan_df = df[orphan_mask].copy()

            orphan_count = len(orphan_df)

            missing_reference_count = int(
                missing_reference.sum()
            )

           

            if orphan_count > 0:

                orphan_df["issue"] = (
                    "INVALID_LEAD_REFERENCE"
                )

                orphan_df.to_csv(
                    os.path.join(
                        REPORT_DIR,
                        f"{name}_orphan_records.csv"
                    ),
                    index=False
                )

            

            if missing_reference_count > 0:

                missing_df = df[
                    missing_reference
                ].copy()

                missing_df["issue"] = (
                    "MISSING_LEAD_REFERENCE"
                )

                missing_df.to_csv(
                    os.path.join(
                        REPORT_DIR,
                        f"{name}_missing_references.csv"
                    ),
                    index=False
                )

            

            df = df[
                ~missing_reference & ~orphan_mask
            ].copy()

    print("Orphan records:", orphan_count)

    print(
        "Missing lead references:",
        missing_reference_count
    )


    output_path = os.path.join(
        OUTPUT_DIR,
        f"{name}_deduplicated.csv"
    )

    df.to_csv(
        output_path,
        index=False
    )

    final_count = len(df)

    print("Final valid records:", final_count)

  

    summary.append({
        "Dataset": name,
        "Original Records": original_count,
        "Duplicate Records Removed": duplicate_count,
        "Orphan Records": orphan_count,
        "Missing Lead References": missing_reference_count,
        "Final Valid Records": final_count
    })




summary_df = pd.DataFrame(summary)

summary_df.to_csv(
    os.path.join(
        REPORT_DIR,
        "deduplication_summary.csv"
    ),
    index=False
)




print("\n\nDEDUPLICATION SUMMARY")
print("--------------------------------")

print(
    summary_df.to_string(index=False)
)

print("\nDeduplicated files saved in:")
print(OUTPUT_DIR)

print("\nReports saved in:")
print(REPORT_DIR)

print("\nCRM DATA DEDUPLICATION COMPLETED")
