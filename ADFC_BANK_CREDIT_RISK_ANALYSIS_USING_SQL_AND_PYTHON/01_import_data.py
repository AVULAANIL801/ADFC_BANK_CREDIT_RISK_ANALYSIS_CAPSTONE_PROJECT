
import pandas as pd
from sqlalchemy import create_engine, URL
from dotenv import load_dotenv
import os

# Load database credentials from .env
load_dotenv()

# Connect to MySQL
connection_url = URL.create(
    "mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=os.getenv("DB_NAME")
)

engine = create_engine(connection_url)

# Import the five SQL tables
try:
    customers = pd.read_sql(
        "SELECT * FROM customers", engine
    )

    credit_scores = pd.read_sql(
        "SELECT * FROM credit_scores", engine
    )

    loan_applications = pd.read_sql(
        "SELECT * FROM loan_applications", engine
    )

    loan_accounts = pd.read_sql(
        "SELECT * FROM loan_accounts", engine
    )

    repayment_history = pd.read_sql(
        "SELECT * FROM repayment_history", engine
    )

    print("ALL TABLES IMPORTED SUCCESSFULLY")

    # Check row and column counts
    print("\nDATASET DIMENSIONS")

    print("Customers:", customers.shape)
    print("Credit Scores:", credit_scores.shape)
    print("Loan Applications:", loan_applications.shape)
    print("Loan Accounts:", loan_accounts.shape)
    print("Repayment History:", repayment_history.shape)

    # Show exact column names
    print("\nCOLUMN NAMES")

    print("Customers:", customers.columns.tolist())
    print("Credit Scores:", credit_scores.columns.tolist())
    print("Loan Applications:", loan_applications.columns.tolist())
    print("Loan Accounts:", loan_accounts.columns.tolist())
    print("Repayment History:", repayment_history.columns.tolist())

    # Save imported tables as CSV
    customers.to_csv("customers.csv", index=False)
    credit_scores.to_csv("credit_scores.csv", index=False)
    loan_applications.to_csv("loan_applications.csv", index=False)
    loan_accounts.to_csv("loan_accounts.csv", index=False)
    repayment_history.to_csv("repayment_history.csv", index=False)

    print("\nCSV FILES SAVED SUCCESSFULLY")

except Exception as e:
    print("IMPORT FAILED")
    print(e)

finally:
    engine.dispose()
