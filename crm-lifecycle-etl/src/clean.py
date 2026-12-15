
import pandas as pd
import os
import re


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
REJECTS_DIR = os.path.join(BASE_DIR, "data", "rejects")

os.makedirs(PROCESSED_DIR, exist_ok=True)
os.makedirs(REJECTS_DIR, exist_ok=True)

files = {
    "leads": "leads.csv",
    "activities": "activities.csv",
    "opportunities": "opportunities.csv",
    "orders": "orders.csv",
    "tickets": "tickets.csv"
}

data = {}

for name, filename in files.items():
    path = os.path.join(RAW_DIR, filename)
    data[name] = pd.read_csv(path, dtype=str)

print("CRM DATA CLEANING STARTED")
print("------------------------")



def clean_text(value):
    if pd.isna(value):
        return None

    value = str(value).strip()

    if value == "":
        return None

    return value



def valid_email(email):
    if pd.isna(email) or str(email).strip() == "":
        return False

    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return bool(re.match(pattern, str(email).strip()))



def clean_phone(phone):
    if pd.isna(phone) or str(phone).strip() == "":
        return None

    digits = re.sub(r"\D", "", str(phone))

    if len(digits) == 10:
        return digits
    else:
        return None



def clean_date(value):
    if value is None:
        return None

    formats = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%b-%Y",
        "%d-%B-%Y",
        "%Y/%m/%d"
    ]

    for fmt in formats:
        try:
            return pd.to_datetime(
                value, format=fmt, errors="raise"
            ).strftime("%Y-%m-%d")
        except (ValueError, TypeError):
            continue

    return None



def clean_amount(value):
    if value is None:
        return None

    value = str(value).strip()
    value = value.replace("$", "").replace(",", "")

    try:
        amount = float(value)

        if amount < 0:
            return None

        return amount

    except ValueError:
        return None



def clean_country(country):
    if pd.isna(country) or str(country).strip() == "":
        return None

    country = str(country).strip().lower()

    if country in ["usa", "us", "united states"]:
        return "United States"
    elif country in ["india", "in"]:
        return "India"
    else:
        return country.title()



leads = data["leads"].copy()

leads["email"] = leads["email"].apply(clean_text)
leads["email"] = leads["email"].apply(
    lambda x: str(x).strip().lower() if pd.notna(x) and str(x).strip() else None
)

leads["phone"] = leads["phone"].apply(clean_text)
leads["phone"] = leads["phone"].apply(clean_phone)

leads["country"] = leads["country"].apply(clean_text)
leads["country"] = leads["country"].apply(clean_country)

leads["lead_status"] = leads["lead_status"].apply(clean_text)
leads["lead_status"] = leads["lead_status"].apply(
    lambda x: x.title() if x else None
)

leads["created_date"] = leads["created_date"].apply(clean_text)
leads["created_date"] = leads["created_date"].apply(clean_date)


lead_reasons = []

for _, row in leads.iterrows():
    reason = []

    if not valid_email(row["email"]):
        reason.append("Missing or invalid email")

    if row["created_date"] is None:
        reason.append("Invalid or missing created_date")

    lead_reasons.append("; ".join(reason))

leads["reject_reason"] = lead_reasons

rejected_leads = leads[leads["reject_reason"] != ""].copy()
clean_leads = leads[leads["reject_reason"] == ""].copy()


clean_leads = clean_leads.drop(columns=["reject_reason"])



activities = data["activities"].copy()

activities["activity_date"] = activities["activity_date"].apply(clean_text)
activities["activity_date"] = activities["activity_date"].apply(clean_date)

activities["activity_type"] = activities["activity_type"].apply(clean_text)
activities["activity_type"] = activities["activity_type"].apply(
    lambda x: x.lower() if x else None
)

activity_reasons = []

for _, row in activities.iterrows():
    reason = []

    if row["activity_date"] is None:
        reason.append("Invalid or missing activity date")
    elif row["activity_date"] > "2026-11-16":
        reason.append("Future-dated activity")

    if row["activity_type"] is None:
        reason.append("Missing activity type")

    activity_reasons.append("; ".join(reason))

activities["reject_reason"] = activity_reasons

rejected_activities = activities[
    activities["reject_reason"] != ""
].copy()

clean_activities = activities[
    activities["reject_reason"] == ""
].drop(columns=["reject_reason"]).copy()



opportunities = data["opportunities"].copy()

opportunities["amount"] = opportunities["amount"].apply(clean_text)
opportunities["amount"] = opportunities["amount"].apply(clean_amount)

opportunities["close_date"] = opportunities["close_date"].apply(clean_text)
opportunities["close_date"] = opportunities["close_date"].apply(clean_date)

opportunities["stage"] = opportunities["stage"].apply(clean_text)
opportunities["stage"] = opportunities["stage"].apply(
    lambda x: x.title() if x else None
)

opportunity_reasons = []

for _, row in opportunities.iterrows():
    reason = []

    if row["amount"] is None:
        reason.append("Invalid or missing amount")

    opportunity_reasons.append("; ".join(reason))

opportunities["reject_reason"] = opportunity_reasons

rejected_opportunities = opportunities[
    opportunities["reject_reason"] != ""
].copy()

clean_opportunities = opportunities[
    opportunities["reject_reason"] == ""
].drop(columns=["reject_reason"]).copy()



orders = data["orders"].copy()

for column in ["order_date", "contract_end_date"]:
    orders[column] = orders[column].apply(clean_text)
    orders[column] = orders[column].apply(clean_date)

orders["amount"] = orders["amount"].apply(clean_text)
orders["amount"] = orders["amount"].apply(clean_amount)

order_reasons = []

for _, row in orders.iterrows():
    reason = []

    if row["amount"] is None:
        reason.append("Invalid or missing amount")

    if row["order_date"] is None:
        reason.append("Invalid or missing order date")

    if row["contract_end_date"] is None:
        reason.append("Invalid or missing contract end date")

    order_reasons.append("; ".join(reason))

orders["reject_reason"] = order_reasons

rejected_orders = orders[orders["reject_reason"] != ""].copy()

clean_orders = orders[
    orders["reject_reason"] == ""
].drop(columns=["reject_reason"]).copy()



tickets = data["tickets"].copy()

tickets["opened_date"] = tickets["opened_date"].apply(clean_text)
tickets["opened_date"] = tickets["opened_date"].apply(clean_date)

for column in ["status", "severity"]:
    tickets[column] = tickets[column].apply(clean_text)
    tickets[column] = tickets[column].apply(
        lambda x: x.title() if x else None
    )

ticket_reasons = []

for _, row in tickets.iterrows():
    reason = []

    if row["opened_date"] is None:
        reason.append("Invalid or missing opened date")

    if row["status"] not in ["Open", "Pending", "Escalated", "Closed"]:
        reason.append("Invalid or missing ticket status")

    if row["severity"] not in ["Low", "Medium", "High"]:
        reason.append("Invalid or missing severity")

    ticket_reasons.append("; ".join(reason))

tickets["reject_reason"] = ticket_reasons

rejected_tickets = tickets[tickets["reject_reason"] != ""].copy()

clean_tickets = tickets[
    tickets["reject_reason"] == ""
].drop(columns=["reject_reason"]).copy()


cleaned_data = {
    "leads": clean_leads,
    "activities": clean_activities,
    "opportunities": clean_opportunities,
    "orders": clean_orders,
    "tickets": clean_tickets
}

rejected_data = {
    "leads": rejected_leads,
    "activities": rejected_activities,
    "opportunities": rejected_opportunities,
    "orders": rejected_orders,
    "tickets": rejected_tickets
}

for name, df in cleaned_data.items():
    df.to_csv(
        os.path.join(PROCESSED_DIR, name + "_clean.csv"),
        index=False
    )

for name, df in rejected_data.items():
    if not df.empty:
        df.to_csv(
            os.path.join(REJECTS_DIR, name + "_rejects.csv"),
            index=False
        )


print("\nCLEANING RESULTS")
print("----------------")

for name in files:
    original_count = len(data[name])
    clean_count = len(cleaned_data[name])
    reject_count = len(rejected_data[name])

    print("\n" + name.upper())
    print("Original records:", original_count)
    print("Clean records:", clean_count)
    print("Rejected records:", reject_count)

print("\nData cleaning completed!")
