
# 03 - BUSINESS ANALYSIS
# ADFC BANK - CREDIT RISK ANALYSIS

print("RUNNING THE UPDATED ADFC BUSINESS ANALYSIS SCRIPT")

import pandas as pd
from pathlib import Path

# 1. LOAD DATA

BASE_DIR = Path(__file__).resolve().parent

def load_csv(filename):
    path = BASE_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"File not found: {filename}")
    return pd.read_csv(path)

customers = load_csv("customers.csv")
credit_scores = load_csv("credit_scores.csv")
loan_applications = load_csv("loan_applications.csv")
loan_accounts = load_csv("loan_accounts.csv")
repayment_history = load_csv("repayment_history.csv")

# 2. CLEAN COLUMN NAMES

for df in [customers, credit_scores, loan_applications,
           loan_accounts, repayment_history]:
    df.columns = df.columns.str.strip()

def clean_text(df, columns):
    for col in columns:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()

clean_text(customers, ["Customer_ID", "State", "Employment_Type"])

clean_text(credit_scores, [
    "Application_ID", "Customer_ID", "Credit_Rating"
])

clean_text(loan_applications, [
    "Application_ID", "Customer_ID", "Loan_Type",
    "Loan_Purpose", "Risk_Category"
])

clean_text(loan_accounts, [
    "Loan_ID", "Application_ID", "Customer_ID", "Loan_Status"
])

clean_text(repayment_history, [
    "Repayment_ID", "Loan_ID", "Customer_ID", "Payment_Status"
])

# 3. STANDARDIZE LOAN TYPE SPELLING

loan_applications["Loan_Type"] = (
    loan_applications["Loan_Type"]
    .str.upper()
    .replace({"VEHICAL LOAN": "VEHICLE LOAN"})
)

# 4. CONVERT NUMERIC COLUMNS

numeric_columns = {
    "credit_scores": [
        "Credit_Score", "Previous_Loan_Defaults"
    ],
    "loan_applications": [
        "Loan_Amount_Requested", "Debt_to_Income_Ratio"
    ],
    "loan_accounts": [
        "Principal_Amount", "Outstanding_Principal",
        "Monthly_EMI", "Default_Flag"
    ],
    "repayment_history": [
        "EMI_Amount", "Default_Flag"
    ]
}

dataframes = {
    "credit_scores": credit_scores,
    "loan_applications": loan_applications,
    "loan_accounts": loan_accounts,
    "repayment_history": repayment_history
}

for table, columns in numeric_columns.items():
    for col in columns:
        if col in dataframes[table].columns:
            dataframes[table][col] = pd.to_numeric(
                dataframes[table][col], errors="coerce"
            )

# 5. HELPER FUNCTIONS

def heading(number, title):
    print(f"\n{number}. {title}")

def show_result(result):
    if result.empty:
        print("No matching records found.")
    else:
        print(result.to_string())

def require_columns(df, columns, table_name):
    missing = [col for col in columns if col not in df.columns]
    if missing:
        raise ValueError(
            f"{table_name} is missing required columns: {missing}"
        )

# QUESTION 1

heading(1, "CUSTOMERS WHO HAVE TAKEN LOANS")

require_columns(
    loan_applications, ["Customer_ID"], "loan_applications"
)

print("Total customers:", len(customers))
print(
    "Unique customers with loan applications:",
    loan_applications["Customer_ID"].nunique()
)

# QUESTION 2

heading(2, "MOST PREFERRED LOAN TYPE")

require_columns(loan_applications, ["Loan_Type"], "loan_applications")

show_result(
    loan_applications["Loan_Type"]
    .value_counts(dropna=False)
    .to_frame("Application_Count")
)

# QUESTION 3

heading(3, "BORROWERS BY STATE")

require_columns(customers, ["Customer_ID", "State"], "customers")

borrowers = loan_applications[["Customer_ID"]].drop_duplicates().merge(
    customers[["Customer_ID", "State"]].drop_duplicates(
        subset=["Customer_ID"]
    ),
    on="Customer_ID",
    how="left"
)

show_result(
    borrowers["State"]
    .fillna("Unknown")
    .value_counts()
    .to_frame("Borrower_Count")
)

# QUESTION 4

heading(4, "LOAN AMOUNT BY EMPLOYMENT CATEGORY")

require_columns(
    loan_applications,
    ["Customer_ID", "Loan_Amount_Requested"],
    "loan_applications"
)
require_columns(
    customers, ["Customer_ID", "Employment_Type"], "customers"
)

employment_data = loan_applications.merge(
    customers[["Customer_ID", "Employment_Type"]].drop_duplicates(
        subset=["Customer_ID"]
    ),
    on="Customer_ID",
    how="left"
)

show_result(
    employment_data.groupby("Employment_Type", dropna=False)
    ["Loan_Amount_Requested"]
    .sum()
    .sort_values(ascending=False)
    .to_frame("Total_Loan_Amount")
)

# QUESTION 5

heading(5, "LOAN PURPOSE ANALYSIS")

require_columns(loan_applications, ["Loan_Purpose"], "loan_applications")

show_result(
    loan_applications["Loan_Purpose"]
    .fillna("Unknown")
    .value_counts()
    .to_frame("Application_Count")
)

# QUESTION 6

heading(6, "RISK CATEGORY DISTRIBUTION")

require_columns(
    loan_applications, ["Risk_Category"], "loan_applications"
)

show_result(
    loan_applications["Risk_Category"]
    .fillna("Unknown")
    .value_counts()
    .to_frame("Applicant_Count")
)

# QUESTION 7

heading(7, "HIGH-RISK APPLICANTS BY LOAN TYPE")

high_risk = loan_applications[
    loan_applications["Risk_Category"]
    .astype("string").str.strip().str.lower().eq("high")
]

show_result(
    high_risk["Loan_Type"]
    .value_counts()
    .to_frame("High_Risk_Applicants")
)

# QUESTION 8

heading(8, "AVERAGE CREDIT SCORE BY RISK CATEGORY")

q8 = credit_scores.merge(
    loan_applications[["Application_ID", "Risk_Category"]],
    on="Application_ID",
    how="inner"
)

show_result(
    q8.groupby("Risk_Category")["Credit_Score"]
    .mean()
    .round(2)
    .sort_values(ascending=False)
    .to_frame("Average_Credit_Score")
)

# QUESTION 9

heading(9, "AVERAGE DTI BY LOAN TYPE")

show_result(
    loan_applications.groupby("Loan_Type")
    ["Debt_to_Income_Ratio"]
    .mean()
    .round(2)
    .sort_values(ascending=False)
    .to_frame("Average_DTI")
)

# QUESTION 10

heading(10, "PREVIOUS LOAN DEFAULTS BY RISK CATEGORY")

q10 = credit_scores.merge(
    loan_applications[["Application_ID", "Risk_Category"]],
    on="Application_ID",
    how="inner"
)

show_result(
    q10.groupby("Risk_Category")["Previous_Loan_Defaults"]
    .sum()
    .sort_values(ascending=False)
    .to_frame("Previous_Default_Count")
)

# QUESTION 11

heading(11, "EMI PAYMENT STATUS DISTRIBUTION")

show_result(
    repayment_history["Payment_Status"]
    .fillna("Unknown")
    .value_counts()
    .to_frame("EMI_Record_Count")
)

# QUESTION 12

heading(12, "MISSED EMI RECORDS BY LOAN TYPE")

q12 = repayment_history.merge(
    loan_accounts[["Loan_ID", "Application_ID"]],
    on="Loan_ID",
    how="left",
    validate="many_to_one"
)

q12 = q12.merge(
    loan_applications[["Application_ID", "Loan_Type"]],
    on="Application_ID",
    how="left",
    validate="many_to_one"
)

missed_emi = q12[
    q12["Payment_Status"]
    .astype("string").str.strip().str.lower().eq("missed")
]

show_result(
    missed_emi.groupby("Loan_Type", dropna=False)
    ["Repayment_ID"]
    .count()
    .sort_values(ascending=False)
    .to_frame("Missed_EMI_Count")
)

print(
    "Missed EMI records without matched loan type:",
    missed_emi["Loan_Type"].isna().sum()
)

# QUESTION 13

heading(13, "DEFAULTED LOANS BY STATE")

q13 = loan_accounts.merge(
    customers[["Customer_ID", "State"]].drop_duplicates(
        subset=["Customer_ID"]
    ),
    on="Customer_ID",
    how="left"
)

defaulted_loans = q13[
    pd.to_numeric(q13["Default_Flag"], errors="coerce").eq(1)
]

show_result(
    defaulted_loans.groupby("State", dropna=False)
    ["Loan_ID"]
    .count()
    .sort_values(ascending=False)
    .to_frame("Defaulted_Loan_Count")
)

# QUESTION 14

heading(14, "TOTAL OUTSTANDING LOAN AMOUNT")

total_outstanding = pd.to_numeric(
    loan_accounts["Outstanding_Principal"],
    errors="coerce"
).sum()

print(f"Total Outstanding Principal: ₹{total_outstanding:,.2f}")

# QUESTION 15

heading(15, "DEFAULTED LOANS BY CREDIT RATING")

q15 = loan_accounts.merge(
    credit_scores[
        ["Application_ID", "Credit_Rating"]
    ].drop_duplicates(subset=["Application_ID"]),
    on="Application_ID",
    how="left"
)

q15["Default_Flag"] = pd.to_numeric(
    q15["Default_Flag"], errors="coerce"
)

defaulted_by_rating = q15[
    q15["Default_Flag"].eq(1)
]

show_result(
    defaulted_by_rating["Credit_Rating"]
    .fillna("Unknown")
    .value_counts()
    .to_frame("Defaulted_Loan_Count")
)

# FINAL RECORD COUNT VERIFICATION

heading("FINAL", "IMPORTED DATASET RECORD COUNTS")

print("Customers:", len(customers))
print("Credit Scores:", len(credit_scores))
print("Loan Applications:", len(loan_applications))
print("Loan Accounts:", len(loan_accounts))
print("Repayment History:", len(repayment_history))

print("\nADFC BANK BUSINESS ANALYSIS COMPLETED")

# CHECK REQUIRED COLUMNS

print("\nCHECKING REQUIRED COLUMNS")

print("\nCREDIT SCORES:")
print(credit_scores.columns.tolist())

print("\nLOAN APPLICATIONS:")
print(loan_applications.columns.tolist())

print("\nLOAN ACCOUNTS:")
print(loan_accounts.columns.tolist())

print("\nREPAYMENT HISTORY:")
print(repayment_history.columns.tolist())
