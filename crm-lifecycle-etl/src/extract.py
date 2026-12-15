
import pandas as pd
import os


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


DATA_DIR = os.path.join(BASE_DIR, "data", "raw")


leads = pd.read_csv(os.path.join(DATA_DIR, "leads.csv"))
activities = pd.read_csv(os.path.join(DATA_DIR, "activities.csv"))
opportunities = pd.read_csv(os.path.join(DATA_DIR, "opportunities.csv"))
orders = pd.read_csv(os.path.join(DATA_DIR, "orders.csv"))
tickets = pd.read_csv(os.path.join(DATA_DIR, "tickets.csv"))


print("CRM DATA EXTRACTION")
print("-------------------")

print("Leads:", len(leads))
print("Activities:", len(activities))
print("Opportunities:", len(opportunities))
print("Orders:", len(orders))
print("Tickets:", len(tickets))

print("\nExtraction completed successfully!")
