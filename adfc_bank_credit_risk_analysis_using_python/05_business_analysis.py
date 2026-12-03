import pandas as pd
import numpy as np
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL
# ADFC BANK - CREDIT RISK AND LOAN ANALYSIS
# 15 BUSINESS QUESTIONS
# ==========================================================

# STEP 1: DATABASE CONNECTION

load_dotenv()

connection_url = URL.create(
    "mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 3306)),
    database=os.getenv("DB_NAME")
)

engine = create_engine(connection_url)

# Create folder for analysis reports
os.makedirs("business_analysis_reports", exist_ok=True)

# STEP 2: HELPER FUNCTIONS

def clean_text(series):
    return series.astype("string").str.strip()


def get_latest_credit_scores(df):
    """Keep the latest credit record for each application."""
    df = df.copy()

    df["Credit_Check_Date_Parsed"] = pd.to_datetime(
        df["Credit_Check_Date"],
        format="%d-%m-%Y",
        errors="coerce"
    )

    df = df.sort_values(
        "Credit_Check_Date_Parsed",
        na_position="first"
    )

    return df.drop_duplicates(
        subset=["Application_ID"],
        keep="last"
    )


def classify_payment_status(status):
    """Standardize repayment status into four categories."""
    status = str(status).strip().lower()

    if "partial" in status:
        return "Partially Paid"

    if "miss" in status or "unpaid" in status or "not paid" in status:
        return "Missed"

    if "late" in status or "delay" in status:
        return "Late"

    if "on time" in status or "ontime" in status:
        return "On Time"

    if status == "paid":
        return "On Time"

    return "Other / Review"

# STEP 3: IMPORT FIVE MYSQL TABLES

try:

    print("\nConnecting to ADFC Bank database...")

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

    print("All five tables imported successfully!")

except Exception as e:
    print("Error:", e)

finally:
    engine.dispose()

    # STEP 4: STANDARDIZE IMPORTANT COLUMNS

    for df, columns in [
        (customers, ["Customer_ID", "State", "Employment_Type"]),
        (loan_applications, [
            "Application_ID", "Customer_ID", "Loan_Type",
            "Loan_Purpose", "Risk_Category", "Application_Status"
        ]),
        (credit_scores, ["Application_ID", "Customer_ID", "Credit_Rating"]),
        (loan_accounts, ["Loan_ID", "Application_ID", "Customer_ID"]),
        (repayment_history, ["Loan_ID", "Customer_ID", "Payment_Status"])
    ]:
        for column in columns:
            df[column] = clean_text(df[column])

    # Convert numerical columns safely

    numeric_columns = {
        "loan_applications": [
            "Loan_Amount_Requested", "Debt_to_Income_Ratio"
        ],
        "credit_scores": [
            "Credit_Score", "Previous_Loan_Defaults"
        ],
        "loan_accounts": [
            "Principal_Amount", "Outstanding_Principal", "Default_Flag"
        ],
        "repayment_history": [
            "Total_Amount_Paid", "Days_Delayed"
        ]
    }

    for column in numeric_columns["loan_applications"]:
        loan_applications[column] = pd.to_numeric(
            loan_applications[column], errors="coerce"
        )

    for column in numeric_columns["credit_scores"]:
        credit_scores[column] = pd.to_numeric(
            credit_scores[column], errors="coerce"
        )

    for column in numeric_columns["loan_accounts"]:
        loan_accounts[column] = pd.to_numeric(
            loan_accounts[column], errors="coerce"
        )

    for column in numeric_columns["repayment_history"]:
        repayment_history[column] = pd.to_numeric(
            repayment_history[column], errors="coerce"
        )

    # Keep the latest credit record per application
    latest_credit = get_latest_credit_scores(credit_scores)

    print("\n" + "=" * 65)
    print("       ADFC BANK - 15 BUSINESS QUESTIONS")
    print("=" * 65)

    # SECTION 1: CUSTOMER AND LOAN ANALYSIS
    #             #              #            #

    print("\nSECTION 1: CUSTOMER AND LOAN ANALYSIS")


    # QUESTION 1:
    # How many customers have taken loans from the bank?

    borrowers = loan_accounts.merge(
        customers[["Customer_ID", "Customer_Name"]],
        on="Customer_ID",
        how="inner"
    )

    q1 = borrowers["Customer_ID"].nunique()

    print("\nQ1. TOTAL CUSTOMERS WHO HAVE TAKEN LOANS")
    print("Total Borrowers:", q1)

    print(
        "Interpretation: The bank has",
        q1,
        "unique customers with loan accounts."
    )
# QUESTION 2:
    # Which loan type is most preferred by customers?

    q2 = loan_applications.groupby(
        "Loan_Type"
    ).agg(
        Total_Customers=("Customer_ID", "nunique"),
        Total_Applications=("Application_ID", "nunique")
    ).reset_index()

    q2 = q2.sort_values(
        "Total_Customers", ascending=False
    )

    print("\nQ2. MOST PREFERRED LOAN TYPE")
    print(q2.to_string(index=False))

    if not q2.empty:
        print(
            "Interpretation: The most preferred loan type is",
            q2.iloc[0]["Loan_Type"]
        )


             # QUESTION 3:
    # Which state has the highest number of customers taking loans?

    # Check available columns
    print("\nBORROWERS COLUMNS:", borrowers.columns.tolist())
    print("\nCUSTOMERS COLUMNS:", customers.columns.tolist())

    # Merge borrower information with customer information
    borrowers_with_state = borrowers.merge(
        customers[["Customer_ID", "State"]],
        on="Customer_ID",
        how="left"
    )

    # Find borrowers in each state
    q3 = borrowers_with_state.groupby(
        "State"
    ).agg(
        Total_Borrowers=("Customer_ID", "nunique")
    ).reset_index()

    # Sort highest to lowest
    q3 = q3.sort_values(
        by="Total_Borrowers",
        ascending=False
    )

    print("\nQ3. STATE WITH HIGHEST NUMBER OF BORROWERS")
    print(q3.to_string(index=False))

    if not q3.empty:
        print(
            "\nInterpretation: The highest number of borrowers belongs to",
            q3.iloc[0]["State"],
            "with",
            q3.iloc[0]["Total_Borrowers"],
            "borrowers."
        )
 # QUESTION 4:
    # Which employment category borrows the highest loan amount?

    employment_data = loan_accounts.merge(
        customers[["Customer_ID", "Employment_Type"]],
        on="Customer_ID",
        how="left"
    )

    q4 = employment_data.groupby(
        "Employment_Type"
    ).agg(
        Total_Loan_Amount=("Principal_Amount", "sum"),
        Total_Loans=("Loan_ID", "nunique")
    ).reset_index()

    q4 = q4.sort_values(
        "Total_Loan_Amount", ascending=False
    )

    print("\nQ4. EMPLOYMENT CATEGORY WITH HIGHEST LOAN AMOUNT")
    print(q4.to_string(index=False))

    if not q4.empty:
        print(
            "Interpretation: The highest borrowing category is",
            q4.iloc[0]["Employment_Type"]
        )
# QUESTION 5:
    # What are the main reasons customers apply for loans?

    q5 = loan_applications.groupby(
        "Loan_Purpose"
    ).agg(
        Total_Applicants=("Customer_ID", "nunique"),
        Total_Applications=("Application_ID", "nunique")
    ).reset_index()

    q5 = q5.sort_values(
        "Total_Applicants", ascending=False
    )

    print("\nQ5. MAIN REASONS FOR LOAN APPLICATIONS")
    print(q5.to_string(index=False))

    if not q5.empty:
        print(
            "Interpretation: The most common loan purpose is",
            q5.iloc[0]["Loan_Purpose"]
        )

# SECTION 2: CREDIT RISK ANALYSIS
    #              #            #            #     

    print("\n\nSECTION 2: CREDIT RISK ANALYSIS")


    # QUESTION 6:
    # How many applicants belong to High, Medium and Low risk?

    q6 = loan_applications.groupby(
        "Risk_Category"
    ).agg(
        Total_Applicants=("Application_ID", "nunique")
    ).reset_index()

    q6 = q6.sort_values(
        "Total_Applicants", ascending=False
    )

    print("\nQ6. APPLICANTS BY RISK CATEGORY")
    print(q6.to_string(index=False)) 

 # QUESTION 7:
    # Which loan type has the highest number of High-risk applicants?

    high_risk_apps = loan_applications[
        loan_applications["Risk_Category"].str.lower() == "high"
    ]

    q7 = high_risk_apps.groupby(
        "Loan_Type"
    ).agg(
        High_Risk_Applicants=("Application_ID", "nunique")
    ).reset_index()

    q7 = q7.sort_values(
        "High_Risk_Applicants", ascending=False
    )

    print("\nQ7. LOAN TYPE WITH MOST HIGH-RISK APPLICANTS")
    print(q7.to_string(index=False))

    if not q7.empty:
        print(
            "Interpretation: The loan type with the most high-risk applicants is",
            q7.iloc[0]["Loan_Type"]
        )

         # QUESTION 8:
    # Average credit score in each risk category

    credit_risk_data = loan_applications[
        ["Application_ID", "Risk_Category"]
    ].merge(
        latest_credit[
            ["Application_ID", "Credit_Score"]
        ],
        on="Application_ID",
        how="inner"
    )

    q8 = credit_risk_data.groupby(
        "Risk_Category"
    ).agg(
        Average_Credit_Score=("Credit_Score", "mean"),
        Total_Applicants=("Application_ID", "nunique")
    ).reset_index()

    q8["Average_Credit_Score"] = q8[
        "Average_Credit_Score"
    ].round(2)

    print("\nQ8. AVERAGE CREDIT SCORE BY RISK CATEGORY")
    print(q8.to_string(index=False))
# QUESTION 9:
    # Which loan type has the highest average DTI ratio?

    q9 = loan_applications.groupby(
        "Loan_Type"
    ).agg(
        Average_DTI=("Debt_to_Income_Ratio", "mean"),
        Total_Applications=("Application_ID", "nunique")
    ).reset_index()

    q9["Average_DTI"] = q9["Average_DTI"].round(3)

    q9 = q9.sort_values(
        "Average_DTI", ascending=False
    )

    print("\nQ9. AVERAGE DEBT-TO-INCOME RATIO BY LOAN TYPE")
    print(q9.to_string(index=False))

    if not q9.empty:
        print(
            "Interpretation: The highest average DTI is for",
            q9.iloc[0]["Loan_Type"]
        )
# QUESTION 10:
    # Applicants with previous defaults in each current risk category

    previous_default_apps = latest_credit[
        latest_credit["Previous_Loan_Defaults"] > 0
    ][["Application_ID", "Previous_Loan_Defaults"]]

    previous_default_data = loan_applications[
        ["Application_ID", "Risk_Category"]
    ].merge(
        previous_default_apps,
        on="Application_ID",
        how="inner"
    )

    q10 = previous_default_data.groupby(
        "Risk_Category"
    ).agg(
        Applicants_With_Previous_Defaults=(
            "Application_ID", "nunique"
        ),
        Total_Previous_Defaults=(
            "Previous_Loan_Defaults", "sum"
        )
    ).reset_index()

    print("\nQ10. PREVIOUS LOAN DEFAULTS BY CURRENT RISK CATEGORY")
    print(q10.to_string(index=False))

    # SECTION 3: EMI REPAYMENT AND LOAN DEFAULT ANALYSIS
    # ======================================================

    print("\n\nSECTION 3: EMI REPAYMENT AND LOAN DEFAULT ANALYSIS")


    # QUESTION 11:
    # How many EMIs are paid on time, late, partially or missed?

    repayment_history["Payment_Category"] = (
        repayment_history["Payment_Status"].apply(
            classify_payment_status
        )
    )

    q11 = repayment_history.groupby(
        "Payment_Category"
    ).agg(
        Total_EMIs=("Repayment_ID", "nunique")
    ).reset_index()

    # Keep the four requested categories in a consistent order
    expected_categories = [
        "On Time", "Late", "Partially Paid", "Missed"
    ]

    q11 = (
        q11.set_index("Payment_Category")
        .reindex(expected_categories, fill_value=0)
        .rename_axis("Payment_Category")
        .reset_index()
    )

    print("\nQ11. EMI PAYMENT STATUS")
    print(q11.to_string(index=False))

    print(
        "Other / Review statuses:",
        (repayment_history["Payment_Category"] == "Other / Review").sum()
    )

 # QUESTION 12:
    # Which loan type has the highest number of missed EMI payments?

    missed_emis = repayment_history[
        repayment_history["Payment_Category"] == "Missed"
    ]

    missed_loan_data = missed_emis.merge(
        loan_accounts[
            ["Loan_ID", "Application_ID"]
        ].drop_duplicates("Loan_ID"),
        on="Loan_ID",
        how="left"
    ).merge(
        loan_applications[
            ["Application_ID", "Loan_Type"]
        ].drop_duplicates("Application_ID"),
        on="Application_ID",
        how="left"
    )

    q12 = missed_loan_data.groupby(
        "Loan_Type"
    ).agg(
        Missed_EMI_Count=("Repayment_ID", "nunique"),
        Affected_Loans=("Loan_ID", "nunique")
    ).reset_index()

    q12 = q12.sort_values(
        "Missed_EMI_Count", ascending=False
    )

    print("\nQ12. LOAN TYPE WITH MOST MISSED EMI PAYMENTS")
    print(q12.to_string(index=False))

    if not q12.empty:
        print(
            "Interpretation: The highest missed EMI count is in",
            q12.iloc[0]["Loan_Type"]
        )
 # QUESTION 13:
    # Which state has the highest number of defaulted loans?

    defaulted_accounts = loan_accounts[
        loan_accounts["Default_Flag"] == 1
    ]

    default_state_data = defaulted_accounts.merge(
        customers[
            ["Customer_ID", "State"]
        ],
        on="Customer_ID",
        how="left"
    )

    q13 = default_state_data.groupby(
        "State"
    ).agg(
        Defaulted_Loans=("Loan_ID", "nunique")
    ).reset_index()

    q13 = q13.sort_values(
        "Defaulted_Loans", ascending=False
    )

    print("\nQ13. STATE WITH MOST DEFAULTED LOANS")
    print(q13.to_string(index=False))

    if not q13.empty:
        print(
            "Interpretation: The highest number of defaulted loans is in",
            q13.iloc[0]["State"]
        )
# QUESTION 14:
    # What is the total outstanding loan amount?

    q14 = loan_accounts["Outstanding_Principal"].sum()

    print("\nQ14. TOTAL OUTSTANDING LOAN AMOUNT")
    print("Outstanding Amount: Rs.", round(q14, 2))

    print(
        "Interpretation: This is the total outstanding principal",
        "across the loan accounts."
    )


    # QUESTION 15:
    # Which credit rating category has the highest number of defaulted loans?

    defaulted_credit_data = defaulted_accounts[
        ["Loan_ID", "Application_ID"]
    ].merge(
        latest_credit[
            ["Application_ID", "Credit_Rating"]
        ],
        on="Application_ID",
        how="left"
    )

    q15 = defaulted_credit_data.groupby(
        "Credit_Rating",
        dropna=False
    ).agg(
        Defaulted_Loans=("Loan_ID", "nunique")
    ).reset_index()

    q15 = q15.sort_values(
        "Defaulted_Loans", ascending=False
    )

    print("\nQ15. DEFAULTED LOANS BY CREDIT RATING")
    print(q15.to_string(index=False))

    if not q15.empty:
        print(
            "Interpretation: The credit rating category with the",
            "most defaulted loans is",
            q15.iloc[0]["Credit_Rating"]
        )

 # STEP 5: EXPORT ALL 15 ANALYSIS REPORTS
    # ======================================================

    reports = {
        "Q01_customers_who_took_loans": pd.DataFrame({
            "Total_Borrowers": [q1]
        }),
        "Q02_preferred_loan_type": q2,
        "Q03_borrowers_by_state": q3,
        "Q04_loan_amount_by_employment": q4,
        "Q05_loan_purpose": q5,
        "Q06_applicants_by_risk": q6,
        "Q07_high_risk_by_loan_type": q7,
        "Q08_credit_score_by_risk": q8,
        "Q09_average_dti_by_loan_type": q9,
        "Q10_previous_defaults_by_risk": q10,
        "Q11_emi_payment_status": q11,
        "Q12_missed_emi_by_loan_type": q12,
        "Q13_defaulted_loans_by_state": q13,
        "Q14_outstanding_loan_amount": pd.DataFrame({
            "Total_Outstanding_Principal": [q14]
        }),
        "Q15_defaulted_loans_by_credit_rating": q15
    }

    for report_name, report_df in reports.items():

        report_df.to_csv(
            f"business_analysis_reports/{report_name}.csv",
            index=False
        )

    print("\n" + "=" * 65)
    print("ALL 15 BUSINESS QUESTIONS ANALYSED SUCCESSFULLY!")
    print("All reports saved in business_analysis_reports folder.")
    print("=" * 65)




    



