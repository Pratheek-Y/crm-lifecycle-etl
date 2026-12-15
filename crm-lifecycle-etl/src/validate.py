
import pandas as pd
import os



BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

PROCESSED_DIR = os.path.join(
    BASE_DIR, "data", "processed"
)

VALIDATION_DIR = os.path.join(
    BASE_DIR, "data", "validation"
)

os.makedirs(VALIDATION_DIR, exist_ok=True)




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
        "id_candidates": ["opportunity_id", "id"],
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




data = {}

for name, config in files.items():

    path = os.path.join(
        PROCESSED_DIR,
        config["file"]
    )

    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Missing file: {path}"
        )

    df = pd.read_csv(path, dtype=str)

    df.columns = df.columns.str.strip()

    data[name] = df




def find_column(df, candidates):

    column_map = {
        col.strip().lower(): col
        for col in df.columns
    }

    for candidate in candidates:

        if candidate.lower() in column_map:
            return column_map[candidate.lower()]

    return None




summary = []
issue_reports = []

print("CRM DATA VALIDATION STARTED")
print("----------------------------")




for name, config in files.items():

    df = data[name]

    original_count = len(df)

    id_column = find_column(
        df,
        config["id_candidates"]
    )

    duplicate_count = 0
    missing_id_count = 0

    print(f"\n{name.upper()}")
    print("----------------------------")

    print("Total records:", original_count)



    if id_column is None:

        print("WARNING: ID column not found.")

        issue_reports.append({
            "dataset": name,
            "issue": "ID_COLUMN_NOT_FOUND",
            "records": original_count
        })

    else:

        missing_ids = (
            df[id_column].isna()
            | df[id_column].str.strip().eq("")
        )

        missing_id_count = int(missing_ids.sum())

        duplicate_mask = (
            df[id_column].notna()
            & df[id_column].str.strip().ne("")
            & df[id_column].duplicated(keep=False)
        )

        duplicate_count = int(
            duplicate_mask.sum()
        )

        print("ID column:", id_column)
        print("Missing IDs:", missing_id_count)
        print("Duplicate ID records:", duplicate_count)

        if missing_id_count > 0:

            missing_df = df[missing_ids].copy()

            missing_df["validation_issue"] = (
                "MISSING_ID"
            )

            missing_df.to_csv(
                os.path.join(
                    VALIDATION_DIR,
                    f"{name}_missing_ids.csv"
                ),
                index=False
            )

        if duplicate_count > 0:

            duplicate_df = df[duplicate_mask].copy()

            duplicate_df["validation_issue"] = (
                "DUPLICATE_ID"
            )

            duplicate_df.to_csv(
                os.path.join(
                    VALIDATION_DIR,
                    f"{name}_duplicates.csv"
                ),
                index=False
            )

        if duplicate_count > 0:

            issue_reports.append({
                "dataset": name,
                "issue": "DUPLICATE_ID",
                "records": duplicate_count
            })

        if missing_id_count > 0:

            issue_reports.append({
                "dataset": name,
                "issue": "MISSING_ID",
                "records": missing_id_count
            })

   

    foreign_candidates = config["foreign_key"]

    orphan_count = 0

    if foreign_candidates:

        foreign_column = find_column(
            df,
            foreign_candidates
        )

        if foreign_column is None:

            print("WARNING: Lead reference column not found.")

        else:

            leads = data["leads"]

            lead_id_column = find_column(
                leads,
                ["lead_id", "id"]
            )

            if lead_id_column is None:

                print("WARNING: Lead ID column not found.")

            else:

                valid_lead_ids = set(
                    leads[lead_id_column]
                    .dropna()
                    .astype(str)
                    .str.strip()
                )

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

                orphan_count = int(
                    orphan_mask.sum()
                )

                print("Orphan lead references:", orphan_count)

                if orphan_count > 0:

                    orphan_df = df[orphan_mask].copy()

                    orphan_df["validation_issue"] = (
                        "INVALID_LEAD_REFERENCE"
                    )

                    orphan_df.to_csv(
                        os.path.join(
                            VALIDATION_DIR,
                            f"{name}_orphan_records.csv"
                        ),
                        index=False
                    )

                    issue_reports.append({
                        "dataset": name,
                        "issue": "INVALID_LEAD_REFERENCE",
                        "records": orphan_count
                    })

                if missing_reference.any():

                    missing_ref_df = df[
                        missing_reference
                    ].copy()

                    missing_ref_df[
                        "validation_issue"
                    ] = "MISSING_LEAD_REFERENCE"

                    missing_ref_df.to_csv(
                        os.path.join(
                            VALIDATION_DIR,
                            f"{name}_missing_lead_references.csv"
                        ),
                        index=False
                    )

                    issue_reports.append({
                        "dataset": name,
                        "issue": "MISSING_LEAD_REFERENCE",
                        "records": int(
                            missing_reference.sum()
                        )
                    })



    summary.append({
        "Dataset": name,
        "Total Records": original_count,
        "Duplicate ID Records": duplicate_count,
        "Missing IDs": missing_id_count,
        "Orphan Records": orphan_count
    })




summary_df = pd.DataFrame(summary)

summary_path = os.path.join(
    VALIDATION_DIR,
    "validation_summary.csv"
)

summary_df.to_csv(
    summary_path,
    index=False
)




issues_path = os.path.join(
    VALIDATION_DIR,
    "all_validation_issues.csv"
)

issues_df = pd.DataFrame(
    issue_reports,
    columns=["dataset", "issue", "records"]
)

issues_df.to_csv(
    issues_path,
    index=False
)




print("\n\nVALIDATION SUMMARY")
print("----------------------------")

print(
    summary_df.to_string(index=False)
)

print("\nValidation reports saved in:")
print(VALIDATION_DIR)

print("\nCRM DATA VALIDATION COMPLETED")
