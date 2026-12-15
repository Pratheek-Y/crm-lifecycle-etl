
import pandas as pd
import os



BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DATA_DIR = os.path.join(
    BASE_DIR, "data"
)

INPUT_DIR = os.path.join(
    DATA_DIR, "deduplicated"
)

OUTPUT_DIR = os.path.join(
    DATA_DIR, "scoring_reports"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)




ACTIVITY_SCORES = {
    "web_visit": 5,
    "form_submit": 15,
    "meeting": 20,
    "email_open": 2,
    "call": 10,
    "demo_request": 25
}




leads_path = os.path.join(
    INPUT_DIR,
    "leads_deduplicated.csv"
)

activities_path = os.path.join(
    INPUT_DIR,
    "activities_deduplicated.csv"
)

if not os.path.exists(leads_path):
    raise FileNotFoundError(
        f"Leads file not found: {leads_path}"
    )

if not os.path.exists(activities_path):
    raise FileNotFoundError(
        f"Activities file not found: {activities_path}"
    )

leads = pd.read_csv(leads_path, dtype=str)

activities = pd.read_csv(
    activities_path,
    dtype=str
)

leads.columns = leads.columns.str.strip()
activities.columns = activities.columns.str.strip()




required_lead_columns = [
    "lead_id",
    "first_name",
    "last_name",
    "company",
    "lead_status",
    "source",
    "owner"
]

required_activity_columns = [
    "activity_id",
    "lead_id",
    "activity_type",
    "activity_date"
]

for column in required_lead_columns:

    if column not in leads.columns:
        raise ValueError(
            f"Missing column in leads: {column}"
        )

for column in required_activity_columns:

    if column not in activities.columns:
        raise ValueError(
            f"Missing column in activities: {column}"
        )




leads["lead_id"] = (
    leads["lead_id"]
    .fillna("")
    .str.strip()
)

activities["lead_id"] = (
    activities["lead_id"]
    .fillna("")
    .str.strip()
)

activities["activity_type"] = (
    activities["activity_type"]
    .fillna("")
    .str.strip()
    .str.lower()
)

activities["activity_date"] = pd.to_datetime(
    activities["activity_date"],
    errors="coerce"
)




activities["activity_score"] = (
    activities["activity_type"]
    .map(ACTIVITY_SCORES)
    .fillna(0)
    .astype(int)
)



unknown_activities = activities[
    ~activities["activity_type"].isin(
        ACTIVITY_SCORES.keys()
    )
].copy()




valid_lead_ids = set(
    leads["lead_id"].dropna()
)

unmatched_activities = activities[
    ~activities["lead_id"].isin(valid_lead_ids)
].copy()



valid_activities = activities[
    activities["lead_id"].isin(valid_lead_ids)
].copy()




lead_scores = (
    valid_activities
    .groupby("lead_id")
    .agg(
        total_score=("activity_score", "sum"),
        total_activities=("activity_id", "count"),
        last_activity_date=("activity_date", "max")
    )
    .reset_index()
)




scored_leads = leads.merge(
    lead_scores,
    on="lead_id",
    how="left"
)

scored_leads["total_score"] = (
    scored_leads["total_score"]
    .fillna(0)
    .astype(int)
)

scored_leads["total_activities"] = (
    scored_leads["total_activities"]
    .fillna(0)
    .astype(int)
)




def classify_lead(score):

    if score <= 10:
        return "Low"

    elif score <= 30:
        return "Medium"

    elif score <= 50:
        return "High"

    else:
        return "Very High"


scored_leads["lead_score_category"] = (
    scored_leads["total_score"]
    .apply(classify_lead)
)



scored_leads.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "leads_scored.csv"
    ),
    index=False
)




valid_activities.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "activities_scored.csv"
    ),
    index=False
)




unknown_activities.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "unknown_activities.csv"
    ),
    index=False
)




unmatched_activities.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "unmatched_activities.csv"
    ),
    index=False
)




category_summary = (
    scored_leads["lead_score_category"]
    .value_counts()
    .reindex(
        ["Low", "Medium", "High", "Very High"],
        fill_value=0
    )
    .reset_index()
)

category_summary.columns = [
    "Lead Category",
    "Number of Leads"
]

category_summary.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "lead_score_summary.csv"
    ),
    index=False
)




print("\nCRM LEAD SCORING STARTED")
print("--------------------------------")

print("\nINPUT SUMMARY")

print("Total leads:", len(leads))

print("Total activities:", len(activities))

print(
    "Valid activities:",
    len(valid_activities)
)

print(
    "Unmatched activities:",
    len(unmatched_activities)
)

print(
    "Unknown activity records:",
    len(unknown_activities)
)


print("\nLEAD SCORING RESULTS")
print("--------------------------------")

print(
    scored_leads[
        [
            "lead_id",
            "first_name",
            "total_score",
            "total_activities",
            "lead_score_category"
        ]
    ].head(10).to_string(index=False)
)


print("\nLEAD CATEGORY SUMMARY")
print("--------------------------------")

print(
    category_summary.to_string(index=False)
)


print("\nOUTPUT FILES SAVED IN:")
print(OUTPUT_DIR)

print("\nCRM LEAD SCORING COMPLETED")
