
import os
import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine, URL
from dotenv import load_dotenv

st.set_page_config(
    page_title="ADFC Bank Dashboard",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_dotenv()


# DATABASE CONNECTION AND DATA IMPORT

@st.cache_data(ttl=300)
def load_data():

    connection_url = URL.create(
        "mysql+pymysql",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "adfc_bank")
    )

    engine = create_engine(connection_url)

    try:
        customers = pd.read_sql("SELECT * FROM customers", engine)
        credit_scores = pd.read_sql("SELECT * FROM credit_scores", engine)
        loan_applications = pd.read_sql("SELECT * FROM loan_applications", engine)
        loan_accounts = pd.read_sql("SELECT * FROM loan_accounts", engine)
        repayment_history = pd.read_sql("SELECT * FROM repayment_history", engine)

    finally:
        engine.dispose()

    return customers, credit_scores, loan_applications, loan_accounts, repayment_history


try:
    customers, credit_scores, loan_applications, loan_accounts, repayment_history = load_data()
    st.success("All five SQL tables imported successfully!")

except Exception as e:
    st.error(f"Database Connection Error: {e}")
    st.stop()


# REQUIRED COLUMN VALIDATION

required_columns = {
    "customers": ["Customer_ID", "State", "Employment_Type"],
    "credit_scores": [
        "Application_ID",
        "Credit_Score",
        "Credit_Check_Date",
        "Credit_Rating",
        "Previous_Loan_Defaults"
    ],
    "loan_applications": [
        "Application_ID",
        "Customer_ID",
        "Loan_Type",
        "Risk_Category"
    ],
    "loan_accounts": [
        "Loan_ID",
        "Application_ID",
        "Customer_ID",
        "Principal_Amount",
        "Outstanding_Principal",
        "Default_Flag"
    ],
    "repayment_history": [
        "Repayment_ID",
        "Loan_ID",
        "Payment_Status"
    ]
}

dataframes = {
    "customers": customers,
    "credit_scores": credit_scores,
    "loan_applications": loan_applications,
    "loan_accounts": loan_accounts,
    "repayment_history": repayment_history
}

for table, columns in required_columns.items():

    missing = [
        column for column in columns
        if column not in dataframes[table].columns
    ]

    if missing:
        st.error(f"Missing columns in {table}: {', '.join(missing)}")
        st.stop()


# DATA CLEANING WITHOUT DELETING IMPORTED RECORDS

for df, columns in [
    (customers, ["Customer_ID", "State", "Employment_Type"]),
    (loan_applications, ["Application_ID", "Customer_ID", "Loan_Type", "Risk_Category"]),
    (credit_scores, ["Application_ID", "Credit_Rating"]),
    (loan_accounts, ["Loan_ID", "Application_ID", "Customer_ID"]),
    (repayment_history, ["Repayment_ID", "Loan_ID", "Payment_Status"])
]:

    for column in columns:
        df[column] = df[column].astype("string").str.strip()


# PRESERVE BLANK CATEGORY VALUES

for df, column in [
    (customers, "Employment_Type"),
    (customers, "State"),
    (loan_applications, "Risk_Category"),
    (loan_applications, "Loan_Type")
]:

    df[column] = df[column].fillna("Blank").replace("", "Blank")


# NUMERIC CONVERSION

for df, columns in [
    (credit_scores, ["Credit_Score", "Previous_Loan_Defaults"]),
    (loan_accounts, ["Principal_Amount", "Outstanding_Principal", "Default_Flag"])
]:

    for column in columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")


# DATE CONVERSION

credit_scores["Credit_Check_Date_Parsed"] = pd.to_datetime(
    credit_scores["Credit_Check_Date"],
    dayfirst=True,
    errors="coerce"
)


# PRESERVE COMPLETE IMPORTED DATA BEFORE APPLYING FILTERS

all_customers = customers.copy()
all_credit_scores = credit_scores.copy()
all_loan_applications = loan_applications.copy()
all_loan_accounts = loan_accounts.copy()
all_repayment_history = repayment_history.copy()


# ORIGINAL SQL ROW COUNTS

original_counts = {
    "customers": len(all_customers),
    "loan_applications": len(all_loan_applications),
    "loan_accounts": len(all_loan_accounts),
    "credit_scores": len(all_credit_scores),
    "repayment_history": len(all_repayment_history)
}


# ORIGINAL UNIQUE ID COUNTS

original_unique_ids = {
    "customers": all_customers["Customer_ID"].nunique(),
    "loan_applications": all_loan_applications["Application_ID"].nunique(),
    "loan_accounts": all_loan_accounts["Loan_ID"].nunique(),
    "credit_scores": all_credit_scores["Application_ID"].nunique(),
    "repayment_history": all_repayment_history["Repayment_ID"].nunique()
}


# LATEST CREDIT RECORD PER APPLICATION

latest_credit_all = (
    all_credit_scores
    .sort_values(
        "Credit_Check_Date_Parsed",
        na_position="first"
    )
    .drop_duplicates(
        subset=["Application_ID"],
        keep="last"
    )
    .copy()
)


# ORIGINAL IMPORTED DATA KPI CALCULATIONS

total_customers = original_unique_ids["customers"]
total_applications = original_unique_ids["loan_applications"]
total_loans = original_unique_ids["loan_accounts"]
total_emi_records = original_unique_ids["repayment_history"]

total_outstanding = all_loan_accounts["Outstanding_Principal"].sum(min_count=1)
total_loan_amount = all_loan_accounts["Principal_Amount"].sum(min_count=1)

average_credit_score = latest_credit_all["Credit_Score"].mean()


# TWO DASHBOARD SLICERS

st.sidebar.title("🎛️ Dashboard Filters")

state_options = sorted(
    all_customers["State"].dropna().unique().tolist()
)

risk_options = sorted(
    all_loan_applications["Risk_Category"].dropna().unique().tolist()
)

selected_state = st.sidebar.selectbox(
    "Select State",
    ["All"] + state_options
)

selected_risk = st.sidebar.selectbox(
    "Select Risk Category",
    ["All"] + risk_options
)


# FILTERED DATA FOR CHARTS AND DETAILED TABLES ONLY

filtered_customers = all_customers.copy()
filtered_applications = all_loan_applications.copy()
filtered_credit = latest_credit_all.copy()
filtered_accounts = all_loan_accounts.copy()
filtered_repayments = all_repayment_history.copy()


# APPLY STATE FILTER

if selected_state != "All":

    filtered_customers = filtered_customers[
        filtered_customers["State"] == selected_state
    ].copy()


# APPLY CUSTOMER RELATIONSHIP FILTER

filtered_applications = filtered_applications[
    filtered_applications["Customer_ID"].isin(
        filtered_customers["Customer_ID"]
    )
].copy()


# APPLY RISK CATEGORY FILTER

if selected_risk != "All":

    filtered_applications = filtered_applications[
        filtered_applications["Risk_Category"] == selected_risk
    ].copy()


# FILTER CREDIT RECORDS

selected_applications = filtered_applications["Application_ID"].dropna().unique()

filtered_credit = filtered_credit[
    filtered_credit["Application_ID"].isin(selected_applications)
].copy()


# FILTER LOAN ACCOUNTS

filtered_accounts = filtered_accounts[
    filtered_accounts["Application_ID"].isin(selected_applications)
].copy()


# FILTER REPAYMENT RECORDS

filtered_repayments = filtered_repayments[
    filtered_repayments["Loan_ID"].isin(
        filtered_accounts["Loan_ID"]
    )
].copy()


# EMI PAYMENT CLASSIFICATION

def classify_payment_status(status):

    if pd.isna(status):
        return "Other / Review"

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


filtered_repayments["Payment_Category"] = (
    filtered_repayments["Payment_Status"].apply(classify_payment_status)
)


# DASHBOARD COLOUR THEME

st.markdown("""
<style>

.stApp {
    background-color: #F2F7FA;
}

h1 {
    color: #12304A;
    font-weight: bold;
}

h2, h3 {
    color: #176B78;
}

section[data-testid="stSidebar"] {
    background-color: #E5EFF4;
}

div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    padding: 12px;
    border-radius: 12px;
    border: 1px solid #C9DCE5;
    box-shadow: 0 2px 6px rgba(18,48,74,0.10);
}

div[data-testid="stMetricLabel"] {
    color: #526B7A;
}

div[data-testid="stMetricValue"] {
    color: #087E8B;
    font-size: 23px;
}

</style>
""", unsafe_allow_html=True)


# DASHBOARD TITLE

st.title("🏦 ADFC BANK")
st.subheader("Credit Risk and Financial Analytics Dashboard")
st.divider()


# AMOUNT FORMATTING

def format_amount(value):

    if pd.isna(value):
        return "₹0"

    if abs(value) >= 1_000_000_000:
        return f"₹{value / 1_000_000_000:.2f}bn"

    if abs(value) >= 1_000_000:
        return f"₹{value / 1_000_000:.2f}M"

    return f"₹{value:,.0f}"


# BANK PERFORMANCE OVERVIEW

st.header("📊 Bank Performance Overview")

c1, c2, c3, c4, c5, c6, c7 = st.columns(7)

c1.metric("Total Customers", f"{total_customers:,}")

c2.metric(
    "Total Outstanding Amount",
    format_amount(total_outstanding)
)

c3.metric("Total Applications", f"{total_applications:,}")

c4.metric(
    "Average Credit Score",
    f"{average_credit_score:,.2f}"
    if pd.notna(average_credit_score) else "N/A"
)

c5.metric("Total Loans", f"{total_loans:,}")

c6.metric(
    "Total Loan Amount",
    format_amount(total_loan_amount)
)

c7.metric("Total EMI Records", f"{total_emi_records:,}")

st.caption(
    "KPIs show complete imported SQL data. State and Risk Category filters "
    "apply to charts and detailed dashboard data."
)

st.divider()


# CREDIT RISK AND LOAN ANALYSIS

st.header("📈 Credit Risk and Loan Analysis")

left, right = st.columns(2)


# CHART 1: LOAN APPLICANTS BY RISK CATEGORY

with left:

    risk_data = (
        filtered_applications
        .groupby("Risk_Category")
        .agg(
            Total_Applicants=("Application_ID", "nunique")
        )
        .reset_index()
    )

    if not risk_data.empty:

        fig1 = px.pie(
            risk_data,
            names="Risk_Category",
            values="Total_Applicants",
            title="Loan Applicants by Risk Category",
            color="Risk_Category",
            color_discrete_map={
                "Medium": "#E3A33B",
                "High": "#D65A5A",
                "Low": "#279B8A",
                "Blank": "#607D9B"
            }
        )

        fig1.update_traces(
            textinfo="percent+label",
            textposition="inside"
        )

        st.plotly_chart(fig1, width="stretch")

    else:
        st.info("No risk category records found for the selected filters.")


# CHART 2: RISK CLASSIFICATION OF PAST DEFAULTERS

with right:

    previous_default_apps = filtered_credit[
        filtered_credit["Previous_Loan_Defaults"] > 0
    ][
        ["Application_ID", "Previous_Loan_Defaults"]
    ]

    previous_default_data = filtered_applications[
        ["Application_ID", "Risk_Category"]
    ].merge(
        previous_default_apps,
        on="Application_ID",
        how="inner"
    )

    default_risk_data = (
        previous_default_data
        .groupby("Risk_Category")
        .agg(
            Applicants_With_Previous_Defaults=(
                "Application_ID", "nunique"
            ),
            Total_Previous_Defaults=(
                "Previous_Loan_Defaults", "sum"
            )
        )
        .reset_index()
    )

    if not default_risk_data.empty:

        fig2 = px.bar(
            default_risk_data,
            x="Risk_Category",
            y="Applicants_With_Previous_Defaults",
            text="Applicants_With_Previous_Defaults",
            title="Risk Classification of Past Defaulters",
            color="Risk_Category",
            color_discrete_map={
                "Medium": "#E3A33B",
                "High": "#D65A5A",
                "Low": "#279B8A",
                "Blank": "#607D9B"
            }
        )

        fig2.update_layout(showlegend=False)

        st.plotly_chart(fig2, width="stretch")

    else:
        st.info("No previous default records found for the selected filters.")


# CHART 3: LOAN DEFAULTS BY STATE

st.subheader("Loan Defaults by State")

defaulted_accounts = filtered_accounts[
    filtered_accounts["Default_Flag"] == 1
].copy()

customer_states = (
    filtered_customers[["Customer_ID", "State"]]
    .drop_duplicates(
        subset=["Customer_ID"],
        keep="first"
    )
)

default_state_data = defaulted_accounts.merge(
    customer_states,
    on="Customer_ID",
    how="left",
    validate="many_to_one"
)

default_state_data["State"] = (
    default_state_data["State"].fillna("Unknown")
)

default_state_data = (
    default_state_data
    .groupby("State")
    .agg(
        Defaulted_Loans=("Loan_ID", "nunique")
    )
    .reset_index()
    .sort_values("Defaulted_Loans", ascending=True)
)

if not default_state_data.empty:

    fig3 = px.bar(
        default_state_data,
        x="Defaulted_Loans",
        y="State",
        orientation="h",
        text="Defaulted_Loans",
        title="Loan Defaults by State",
        color="Defaulted_Loans",
        color_continuous_scale=[
            "#B8D8E2",
            "#176B78"
        ]
    )

    st.plotly_chart(fig3, width="stretch")

else:
    st.info("No state-wise default records found for the selected filters.")


# EMPLOYMENT AND EMI ANALYSIS

st.header("💼 Employment and EMI Analysis")

left, right = st.columns(2)


# CHART 4: TOTAL LOAN AMOUNT BY EMPLOYMENT STATUS

with left:

    customer_employment = (
        filtered_customers[["Customer_ID", "Employment_Type"]]
        .drop_duplicates(
            subset=["Customer_ID"],
            keep="first"
        )
    )

    employment_data = filtered_accounts.merge(
        customer_employment,
        on="Customer_ID",
        how="left",
        validate="many_to_one"
    )

    employment_data["Employment_Type"] = (
        employment_data["Employment_Type"].fillna("Unknown")
    )

    employment_data = (
        employment_data
        .groupby("Employment_Type")
        .agg(
            Total_Loan_Amount=("Principal_Amount", "sum"),
            Total_Loans=("Loan_ID", "nunique")
        )
        .reset_index()
        .sort_values("Total_Loan_Amount", ascending=False)
    )

    if not employment_data.empty:

        fig4 = px.bar(
            employment_data,
            x="Employment_Type",
            y="Total_Loan_Amount",
            text_auto=".3s",
            title="Total Loan Amount by Employment Status",
            color="Employment_Type",
            color_discrete_sequence=[
                "#087E8B",
                "#4B9DB0",
                "#D9826B",
                "#E3A33B",
                "#279B8A",
                "#607D9B"
            ]
        )

        fig4.update_layout(showlegend=False)

        st.plotly_chart(fig4, width="stretch")

    else:
        st.info("No employment loan data found for the selected filters.")


# CHART 5: EMI PAYMENT DISTRIBUTION

with right:

    expected_categories = [
        "On Time",
        "Late",
        "Partially Paid",
        "Missed",
        "Other / Review"
    ]

    payment_data = (
        filtered_repayments
        .groupby("Payment_Category")
        .size()
        .reindex(expected_categories, fill_value=0)
        .rename("Total_EMIs")
        .rename_axis("Payment_Category")
        .reset_index()
    )

    if payment_data["Total_EMIs"].sum() > 0:

        fig5 = px.treemap(
            payment_data,
            path=["Payment_Category"],
            values="Total_EMIs",
            title="EMI Payment Distribution by Status",
            color="Payment_Category",
            color_discrete_map={
                "On Time": "#279B8A",
                "Late": "#E3A33B",
                "Partially Paid": "#4B9DB0",
                "Missed": "#D65A5A",
                "Other / Review": "#607D9B"
            }
        )

        st.plotly_chart(fig5, width="stretch")

    else:
        st.info("No EMI payment records found for the selected filters.")


st.divider()


# DATABASE IMPORT VERIFICATION

with st.expander("SQL Imported Records Verification"):

    verification_data = pd.DataFrame({
        "SQL Table": [
            "customers",
            "loan_applications",
            "loan_accounts",
            "credit_scores",
            "repayment_history"
        ],
        "Imported Records": [
            original_counts["customers"],
            original_counts["loan_applications"],
            original_counts["loan_accounts"],
            original_counts["credit_scores"],
            original_counts["repayment_history"]
        ]
    })

    st.subheader("Imported SQL Record Counts")

    st.dataframe(
        verification_data,
        width="stretch",
        hide_index=True
    )

    st.subheader("Unique ID Verification")

    unique_data = pd.DataFrame({
        "SQL Table": [
            "customers",
            "loan_applications",
            "loan_accounts",
            "credit_scores",
            "repayment_history"
        ],
        "Total Rows": [
            original_counts["customers"],
            original_counts["loan_applications"],
            original_counts["loan_accounts"],
            original_counts["credit_scores"],
            original_counts["repayment_history"]
        ],
        "Unique IDs": [
            original_unique_ids["customers"],
            original_unique_ids["loan_applications"],
            original_unique_ids["loan_accounts"],
            original_unique_ids["credit_scores"],
            original_unique_ids["repayment_history"]
        ]
    })

    st.dataframe(
        unique_data,
        width="stretch",
        hide_index=True
    )


# DETAILED DASHBOARD DATA

with st.expander("View Detailed Dashboard Data"):

    st.subheader("Customers")
    st.dataframe(filtered_customers, width="stretch")

    st.subheader("Loan Applications")
    st.dataframe(filtered_applications, width="stretch")

    st.subheader("Loan Accounts")
    st.dataframe(filtered_accounts, width="stretch")

    st.subheader("Latest Credit Scores")
    st.dataframe(filtered_credit, width="stretch")

    st.subheader("Repayment History")
    st.dataframe(filtered_repayments, width="stretch")


st.success("ADFC Bank Analytics Dashboard Loaded Successfully!")

st.caption(
    "Developed using Python, Streamlit, Plotly, Pandas and MySQL."
)