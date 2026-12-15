
import pandas as pd
import sqlite3
import os

print("CRM SQLITE DATABASE LOADING STARTED")
print("------------------------------------")

# Step 1: Define project paths
data_folder = "data/processed"

database_folder = "data/database"

os.makedirs(database_folder, exist_ok=True)

database_path = os.path.join(
    database_folder,
    "crm_database.db"
)

# Step 2: Define CSV files and SQL table names
files = {
    "leads_clean.csv": "leads",
    "activities_clean.csv": "activities",
    "opportunities_clean.csv": "opportunities",
    "orders_clean.csv": "orders",
    "tickets_clean.csv": "tickets",
    "leads_lifecycle.csv": "leads_lifecycle",
    "converted_customers.csv": "converted_customers",
    "customer_summary.csv": "customer_summary"
}

# Step 3: Connect to SQLite database
connection = sqlite3.connect(database_path)

print("\nDATABASE CREATED:")
print(database_path)

# Step 4: Load CSV files into SQL tables
print("\nLOADING DATA INTO SQLITE")
print("------------------------")

for filename, table_name in files.items():

    file_path = os.path.join(data_folder, filename)

    if not os.path.exists(file_path):
        print("FILE NOT FOUND:", filename)
        continue

    df = pd.read_csv(file_path)

    df.to_sql(
        table_name,
        connection,
        if_exists="replace",
        index=False
    )

    print(
        table_name,
        "->",
        len(df),
        "records loaded"
    )

# Step 5: Create indexes for lead_id
cursor = connection.cursor()

for table_name in [
    "leads",
    "activities",
    "leads_lifecycle"
]:

    cursor.execute(
        f"PRAGMA table_info({table_name})"
    )

    columns = [
        row[1] for row in cursor.fetchall()
    ]

    if "lead_id" in columns:

        cursor.execute(
            f"CREATE INDEX IF NOT EXISTS "
            f"idx_{table_name}_lead_id "
            f"ON {table_name}(lead_id)"
        )

# Step 6: Verify database tables
print("\nDATABASE TABLES")
print("----------------")

cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    ORDER BY name
""")

tables = cursor.fetchall()

for table in tables:

    table_name = table[0]

    cursor.execute(
        f'SELECT COUNT(*) FROM "{table_name}"'
    )

    count = cursor.fetchone()[0]

    print(table_name, ":", count, "records")

# Step 7: Close connection
connection.commit()
connection.close()

print("\nDATABASE LOADING COMPLETED")
print("Database:", database_path)
