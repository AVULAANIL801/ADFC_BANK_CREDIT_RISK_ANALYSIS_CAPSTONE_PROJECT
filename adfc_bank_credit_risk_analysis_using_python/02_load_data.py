
import pandas as pd
from sqlalchemy import create_engine, URL

# STEP 1: MySQL Database Connection
connection_url = URL.create(
    "mysql+pymysql",
    username="root",
    password="Anil*#99",
    host="localhost",
    port=3306,
    database="adfc_bank"
)

# STEP 2: Create Engine
engine = create_engine(connection_url)

# STEP 3: Import All Five Tables
try:

    customers = pd.read_sql("SELECT * FROM customers", engine)

    credit_scores = pd.read_sql("SELECT * FROM credit_scores", engine)

    loan_applications = pd.read_sql("SELECT * FROM loan_applications", engine)

    loan_accounts = pd.read_sql("SELECT * FROM loan_accounts", engine)

    repayment_history = pd.read_sql("SELECT * FROM repayment_history", engine)

    print("ALL TABLES IMPORTED SUCCESSFULLY!")

    # STEP 4: Dataset Dimensions
    print("\nDATASET DIMENSIONS")

    print("Customers:", customers.shape)
    print("Credit Scores:", credit_scores.shape)
    print("Loan Applications:", loan_applications.shape)
    print("Loan Accounts:", loan_accounts.shape)
    print("Repayment History:", repayment_history.shape)

    # STEP 5: Display First Five Records

    print("\nCUSTOMERS DATA")
    print(customers.head())

    print("\nCREDIT SCORES DATA")
    print(credit_scores.head())

    print("\nLOAN APPLICATIONS DATA")
    print(loan_applications.head())

    print("\nLOAN ACCOUNTS DATA")
    print(loan_accounts.head())

    print("\nREPAYMENT HISTORY DATA")
    print(repayment_history.head())

except Exception as e:

    print("DATA IMPORT FAILED!")
    print("Error:", e)

finally:
    engine.dispose()

import pandas as pd
from sqlalchemy import create_engine, URL

# STEP 1: MySQL Database Connection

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

    # STEP 2: Import All Tables

    tables = {
        "Customers": "customers",
        "Credit Scores": "credit_scores",
        "Loan Applications": "loan_applications",
        "Loan Accounts": "loan_accounts",
        "Repayment History": "repayment_history"
    }

    data = {}

    for name, table in tables.items():
        data[name] = pd.read_sql(
            f"SELECT * FROM `{table}`", engine
        )

    print("=" * 60)
    print("ADFC BANK - DATA EXPLORATION")
    print("=" * 60)

    # STEP 3: Dataset Dimensions

    print("\n1. DATASET DIMENSIONS")

    for name, df in data.items():
        print(f"\n{name}")
        print("Rows:", df.shape[0])
        print("Columns:", df.shape[1])

    # STEP 4: Column Names and Data Types

    print("\n2. COLUMN NAMES AND DATA TYPES")

    for name, df in data.items():
        print(f"\n{name}")
        print(df.dtypes)

    # STEP 5: Missing Values

    print("\n3. MISSING VALUES")

    for name, df in data.items():
        print(f"\n{name}")
        print(df.isnull().sum())

    # STEP 6: Duplicate Records

    print("\n4. DUPLICATE RECORDS")

    for name, df in data.items():
        print(f"{name}: {df.duplicated().sum()}")

    # STEP 7: Statistical Summary

    print("\n5. STATISTICAL SUMMARY")

    for name, df in data.items():
        print(f"\n{name}")
        print(df.describe(include="all").to_string())

    # STEP 8: Unique Values

    print("\n6. UNIQUE VALUES")

    for name, df in data.items():
        print(f"\n{name}")

        for column in df.columns:
            print(
                column, ":", df[column].nunique()
            )

    # STEP 9: Numerical Correlation

    print("\n7. NUMERICAL CORRELATION")

    for name, df in data.items():

        numeric_df = df.select_dtypes(
            include="number"
        )

        if numeric_df.shape[1] >= 2:
            print(f"\n{name}")
            print(numeric_df.corr().round(2))

    # STEP 10: Save EDA Reports

    for name, df in data.items():

        file_name = name.lower().replace(" ", "_")

        df.describe(include="all").to_csv(
            f"{file_name}_summary.csv"
        )

        df.isnull().sum().to_csv(
            f"{file_name}_missing_values.csv"
        )

    print("\nEDA COMPLETED SUCCESSFULLY!")
    print("EDA reports saved as CSV files.")

except Exception as e:

    print("EDA FAILED!")
    print("Error:", e)

finally:
    engine.dispose()
