
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text, inspect

# Step 1: Load environment variables
load_dotenv()

# Step 2: MySQL credentials
connection_url = URL.create(
    "mysql+pymysql",
    username="root",
    password="Anil*#99",
    host="localhost",
    port=3306,
    database="adfc_bank"
)

# Step 3: Create database engine
engine = create_engine(connection_url)

# Step 4: Test connection
try:
    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT DATABASE()")
        )

        print("Successfully connected to MySQL!")
        print("Database:", result.scalar())

    # Step 5: Display available tables
    inspector = inspect(engine)

    tables = inspector.get_table_names()

    print("\nAvailable Database Tables:")

    expected_tables = [
        "customers",
        "credit_scores",
        "loan_applications",
        "loan_accounts",
        "repayment_history"
    ]

    for table in expected_tables:
        if table in tables:
            print("✓", table)
        else:
            print("✗", table, "- Not found in database")

except Exception as e:
    print("Database connection failed!")
    print("Error:", e)

finally:
    engine.dispose()
