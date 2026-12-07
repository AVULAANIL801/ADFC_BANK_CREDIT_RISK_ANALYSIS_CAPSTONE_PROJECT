import pandas as pd

# LOAD CSV FILES

customers = pd.read_csv("customers.csv")
credit_scores = pd.read_csv("credit_scores.csv")
loan_applications = pd.read_csv("loan_applications.csv")
loan_accounts = pd.read_csv("loan_accounts.csv")
repayment_history = pd.read_csv("repayment_history.csv")

print("ALL FIVE DATASETS LOADED SUCCESSFULLY")


# HELPER FUNCTIONS

def clean_name(name):
    return str(name).lower().replace("_", "").replace(" ", "")


def find_col(df, names):
    columns = {clean_name(c): c for c in df.columns}

    for name in names:
        name = clean_name(name)
        if name in columns:
            return columns[name]

    for name in names:
        name = clean_name(name)
        for col in columns:
            if name in col:
                return columns[col]

    return None


def show(title, result):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

    if result is None:
        print("Required column/data not found.")
    elif isinstance(result, (pd.Series, pd.DataFrame)) and result.empty:
        print("Required column/data not found.")
    else:
        print(result)


def group_count(df, col):
    if col and col in df.columns:
        return df[col].value_counts()
    return None


def group_sum(df, group_col, value_col):
    if group_col and value_col:
        return df.groupby(group_col)[value_col].sum().sort_values(
            ascending=False
        )
    return None


def group_mean(df, group_col, value_col):
    if group_col and value_col:
        return df.groupby(group_col)[value_col].mean().round(2)
    return None


# FIND IMPORTANT COLUMNS

customer_id = find_col(customers, ["customer_id", "customerid"])
app_customer_id = find_col(
    loan_applications, ["customer_id", "customerid"]
)
score_customer_id = find_col(
    credit_scores, ["customer_id", "customerid"]
)

app_id = find_col(
    loan_applications, ["application_id", "loan_application_id"]
)

account_customer_id = find_col(
    loan_accounts, ["customer_id", "customerid"]
)

account_loan_id = find_col(
    loan_accounts, ["loan_id", "loan_account_id", "account_id"]
)

app_loan_id = find_col(
    loan_applications, ["loan_id", "loan_account_id"]
)

state_col = find_col(
    customers, ["state", "customer_state", "state_name"]
)

employment_col = find_col(
    customers, ["employment_category", "employment_status",
                "employment_type", "occupation"]
)

loan_type_col = find_col(
    loan_applications, ["loan_type", "loantype"]
)

risk_col = find_col(
    loan_applications, ["risk_category", "risk_level"]
)

loan_amount_col = find_col(
    loan_applications, ["loan_amount", "requested_amount",
                        "application_amount"]
)

reason_col = find_col(
    loan_applications, ["loan_purpose", "application_reason",
                        "loan_reason", "purpose"]
)

dti_col = find_col(
    loan_applications, ["debt_to_income_ratio", "dti", "dti_ratio"]
)

score_col = find_col(
    credit_scores, ["credit_score", "creditscore", "score"]
)

rating_col = find_col(
    credit_scores, ["credit_rating", "rating_category",
                    "credit_grade", "rating"]
)

previous_default_col = find_col(
    loan_applications, ["previous_default", "past_default",
                        "prior_default", "previous_loan_default"]
)

default_col = find_col(
    loan_accounts, ["default_status", "default_flag",
                    "is_defaulted", "loan_status"]
)

outstanding_col = find_col(
    loan_accounts, ["outstanding_amount", "outstanding_balance",
                    "remaining_balance"]
)

emi_status_col = find_col(
    repayment_history, ["emi_status", "payment_status",
                        "repayment_status", "status"]
)

repayment_loan_id = find_col(
    repayment_history, ["loan_id", "loan_account_id", "account_id"]
)


# CLEAN LOAN TYPE

if loan_type_col:
    loan_applications["Loan_Type_Clean"] = (
        loan_applications[loan_type_col]
        .astype("string")
        .str.strip()
        .str.upper()
        .replace({
            "PERSONAL LOAN": "Personal Loan",
            "HOME LOAN": "Home Loan",
            "VEHICLE LOAN": "Vehicle Loan",
            "VEHICAL LOAN": "Vehicle Loan",
            "BUSINESS LOAN": "Business Loan",
            "EDUCATION LOAN": "Education Loan"
        })
    )

    loan_type_col = "Loan_Type_Clean"


# JOIN CUSTOMER DETAILS

applications_data = loan_applications.copy()

if customer_id and app_customer_id:
    applications_data = applications_data.merge(
        customers,
        left_on=app_customer_id,
        right_on=customer_id,
        how="left",
        suffixes=("", "_customer")
    )


# 1. CUSTOMERS WHO TOOK LOANS

if app_customer_id:
    result = loan_applications[app_customer_id].nunique()
else:
    result = len(loan_applications)

show("1. Customers who have taken loans", result)


# 2. MOST PREFERRED LOAN TYPE

result = group_count(loan_applications, loan_type_col)
show("2. Most preferred loan type", result)


# 3. STATE WITH MOST LOAN CUSTOMERS

if state_col and customer_id and app_customer_id:
    state_data = loan_applications[
        [app_customer_id]
    ].drop_duplicates()

    state_data = state_data.merge(
        customers[[customer_id, state_col]],
        left_on=app_customer_id,
        right_on=customer_id,
        how="left"
    )

    result = state_data[state_col].value_counts()
else:
    result = None

show("3. Customers taking loans by state", result)


# 4. EMPLOYMENT CATEGORY BY LOAN AMOUNT

if employment_col and loan_amount_col:
    result = group_sum(
        applications_data,
        employment_col,
        loan_amount_col
    )
else:
    result = None

show("4. Loan amount by employment category", result)


# 5. MAIN LOAN APPLICATION REASONS

result = group_count(loan_applications, reason_col)
show("5. Main reasons for loan applications", result)


# 6. APPLICANTS BY RISK CATEGORY

result = group_count(loan_applications, risk_col)
show("6. Applicants by High, Medium and Low risk", result)


# 7. HIGH-RISK APPLICANTS BY LOAN TYPE

if risk_col and loan_type_col:
    high_risk = loan_applications[
        loan_applications[risk_col]
        .astype(str).str.lower().str.contains("high")
    ]

    result = group_count(high_risk, loan_type_col)
else:
    result = None

show("7. High-risk applicants by loan type", result)


# 8. AVERAGE CREDIT SCORE BY RISK

if score_customer_id and app_customer_id and score_col and risk_col:
    risk_score = loan_applications[
        [app_customer_id, risk_col]
    ].merge(
        credit_scores[[score_customer_id, score_col]],
        left_on=app_customer_id,
        right_on=score_customer_id,
        how="left"
    )

    result = group_mean(risk_score, risk_col, score_col)
else:
    result = None

show("8. Average credit score by risk category", result)


# 9. AVERAGE DTI BY LOAN TYPE

if loan_type_col and dti_col:
    result = group_mean(
        loan_applications,
        loan_type_col,
        dti_col
    )
else:
    result = None

show("9. Average debt-to-income ratio by loan type", result)


# 10. PREVIOUS DEFAULT BY CURRENT RISK

if risk_col and previous_default_col:
    previous = loan_applications[
        loan_applications[previous_default_col]
        .astype(str).str.lower().isin(
            ["yes", "1", "true", "default", "defaulted"]
        )
    ]

    result = group_count(previous, risk_col)
else:
    result = None

show("10. Previous defaults by current risk category", result)


# 11. EMI PAYMENT STATUS

result = group_count(repayment_history, emi_status_col)
show("11. EMI payment status counts", result)


# 12. MISSED EMI BY LOAN TYPE

result = None

if (emi_status_col and loan_type_col and repayment_loan_id
        and account_loan_id and app_loan_id):
    missed = repayment_history[
        repayment_history[emi_status_col]
        .astype(str).str.lower().str.contains("miss")
    ]

    missed = missed.merge(
        loan_accounts[[account_loan_id, app_loan_id]],
        left_on=repayment_loan_id,
        right_on=account_loan_id,
        how="left"
    )

    missed = missed.merge(
        loan_applications[[app_loan_id, loan_type_col]],
        on=app_loan_id,
        how="left"
    )

    result = group_count(missed, loan_type_col)

show("12. Missed EMI payments by loan type", result)


# 13. DEFAULTED LOANS BY STATE

if default_col and state_col and account_customer_id and customer_id:
    defaulted = loan_accounts[
        loan_accounts[default_col]
        .astype(str).str.lower().isin(
            ["default", "defaulted", "yes", "1", "true"]
        )
    ]

    defaulted = defaulted.merge(
        customers[[customer_id, state_col]],
        left_on=account_customer_id,
        right_on=customer_id,
        how="left"
    )

    result = group_count(defaulted, state_col)
else:
    result = None

show("13. Defaulted loans by state", result)


# 14. TOTAL OUTSTANDING AMOUNT

if outstanding_col:
    result = loan_accounts[outstanding_col].sum()
else:
    result = None

show("14. Total outstanding loan amount", result)


# 15. DEFAULTS BY CREDIT RATING

if default_col and rating_col and account_customer_id and score_customer_id:
    defaulted = loan_accounts[
        loan_accounts[default_col]
        .astype(str).str.lower().isin(
            ["default", "defaulted", "yes", "1", "true"]
        )
    ]

    defaulted = defaulted.merge(
        credit_scores[[score_customer_id, rating_col]],
        left_on=account_customer_id,
        right_on=score_customer_id,
        how="left"
    )

    result = group_count(defaulted, rating_col)
else:
    result = None

show("15. Defaulted loans by credit rating", result)


# DONE

print("\n" + "=" * 60)
print("BUSINESS ANALYSIS COMPLETED")
print("=" * 60)