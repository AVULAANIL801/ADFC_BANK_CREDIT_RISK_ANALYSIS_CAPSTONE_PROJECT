
import pandas as pd
from sqlalchemy import create_engine, URL, inspect

# STEP 1: MySQL Connection

connection_url = URL.create(
    "mysql+pymysql",
    username="root",
    password="Anil*#99",
    host="localhost",
    port=3306,
    database="adfc_bank"
)

engine = create_engine(connection_url)

try:

    # STEP 2: Inspect Database Tables

    inspector = inspect(engine)

    tables = [
        "customers",
        "credit_scores",
        "loan_applications",
        "loan_accounts",
        "repayment_history"
    ]

    print("=" * 60)
    print("ADFC BANK - TABLE STRUCTURE")
    print("=" * 60)

    for table in tables:

        print("\nTABLE NAME:", table)
        print("-" * 50)

        columns = inspector.get_columns(table)

        for column in columns:
            print(
                column["name"],
                "|",
                column["type"]
            )

        # Display first 3 records
        df = pd.read_sql(
            f"SELECT * FROM `{table}` LIMIT 3",
            engine
        )

        print("\nSAMPLE RECORDS:")
        print(df.to_string(index=False))

    print("\nTABLE STRUCTURE CHECK COMPLETED!")

except Exception as e:

    print("Error:", e)

finally:
    engine.dispose()

