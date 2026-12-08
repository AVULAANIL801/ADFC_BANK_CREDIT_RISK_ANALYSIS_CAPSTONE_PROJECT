
import os
import pandas as pd
import streamlit as st
import plotly.express as px
from sqlalchemy import create_engine
from dotenv import load_dotenv

# 1. PAGE SETTINGS

load_dotenv()

st.set_page_config(
    page_title="ADFC Bank Dashboard",
    page_icon="🏦",
    layout="wide"
)

# 2. SQL CONNECTION

user = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")
host = os.getenv("DB_HOST", "localhost")
port = os.getenv("DB_PORT", "3306")
database = os.getenv("DB_NAME", "adfc_bank")

engine = create_engine(
    f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
)

# 3. LOAD ALL FIVE TABLES

@st.cache_data
def load_data():
    return {
        "customers": pd.read_sql("SELECT * FROM customers", engine),
        "applications": pd.read_sql("SELECT * FROM loan_applications", engine),
        "accounts": pd.read_sql("SELECT * FROM loan_accounts", engine),
        "scores": pd.read_sql("SELECT * FROM credit_scores", engine),
        "repayments": pd.read_sql("SELECT * FROM repayment_history", engine)
    }

try:
    data = load_data()
except Exception as e:
    st.error("SQL connection failed. Check your .env file.")
    st.code(str(e))
    st.stop()

customers = data["customers"].copy()
applications = data["applications"].copy()
accounts = data["accounts"].copy()
scores = data["scores"].copy()
repayments = data["repayments"].copy()

# 4. BASIC DATA CLEANING

for df in [customers, applications, accounts, scores, repayments]:
    if "Customer_ID" in df.columns:
        df["Customer_ID"] = (
            df["Customer_ID"].astype(str).str.strip().str.upper()
        )

customers = customers.drop_duplicates("Customer_ID")

for col in ["State"]:
    customers[col] = customers[col].fillna("Unknown").astype(str).str.strip().str.title()

for col in ["Risk_Category", "Employment_Status"]:
    applications[col] = (
        applications[col].fillna("Unknown").astype(str).str.strip().str.title()
    )

repayments["Payment_Status"] = (
    repayments["Payment_Status"].fillna("Unknown")
    .astype(str).str.strip().str.title()
    .replace({"Partail": "Partial"})
)

for df, cols in [
    (accounts, ["Outstanding_Principal", "Principal_Amount", "Default_Flag"]),
    (scores, ["Credit_Score", "Previous_Loan_Defaults"]),
    (applications, ["Loan_Amount_Requested"])
]:
    for col in cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# 5. DASHBOARD TITLE

st.title("🏦 ADFC BANK")
st.subheader("Credit Risk and Financial Analytics Dashboard")
st.markdown("### 📊 Bank Performance Overview")

# 6. KPI CALCULATIONS - FULL SQL DATA

total_customers = customers["Customer_ID"].nunique()
total_applications = len(applications)
total_loans = accounts["Loan_ID"].nunique()
total_emi = len(repayments)

outstanding = accounts["Outstanding_Principal"].sum()
loan_amount = accounts["Principal_Amount"].sum()
avg_score = scores["Credit_Score"].mean()

def money(value):
    return f"₹{value:,.0f}"

k1, k2, k3, k4 = st.columns(4)

k1.metric("Total Customers", f"{total_customers:,}")
k2.metric("Total Outstanding Amount", money(outstanding))
k3.metric("Total Applications", f"{total_applications:,}")
k4.metric("Average Credit Score", f"{avg_score:.2f}")

k5, k6, k7 = st.columns(3)

k5.metric("Total Loans", f"{total_loans:,}")
k6.metric("Total Loan Amount", money(loan_amount))
k7.metric("Total EMI Records", f"{total_emi:,}")

st.caption("KPIs represent all imported SQL records. Filters do not change KPI totals.")

# 7. DASHBOARD FILTERS

st.markdown("### 🎛️ Dashboard Filters")

f1, f2 = st.columns(2)

with f1:
    employment = st.multiselect(
        "Employment Status",
        sorted(applications["Employment_Status"].dropna().unique())
    )

with f2:
    risk = st.multiselect(
        "Risk Category",
        sorted(applications["Risk_Category"].dropna().unique())
    )

# 8. FILTER APPLICATIONS

filtered_applications = applications.copy()

if employment:
    filtered_applications = filtered_applications[
        filtered_applications["Employment_Status"].isin(employment)
    ]

if risk:
    filtered_applications = filtered_applications[
        filtered_applications["Risk_Category"].isin(risk)
    ]

application_ids = filtered_applications["Application_ID"].unique()
customer_ids = filtered_applications["Customer_ID"].unique()

filtered_customers = customers[
    customers["Customer_ID"].isin(customer_ids)
].copy()

filtered_accounts = accounts[
    accounts["Application_ID"].isin(application_ids)
].copy()

filtered_scores = scores[
    scores["Application_ID"].isin(application_ids)
].copy()

filtered_repayments = repayments[
    repayments["Loan_ID"].isin(filtered_accounts["Loan_ID"])
].copy()

# 9. CHART 1 - RISK CATEGORY

st.markdown("## 📈 Credit Risk and Loan Analysis")

c1, c2 = st.columns(2)

with c1:
    st.markdown("### Loan Applicants by Risk Category")

    chart = filtered_applications["Risk_Category"].value_counts().reset_index()
    chart.columns = ["Risk Category", "Applicants"]

    if not chart.empty:
        fig = px.pie(
            chart,
            names="Risk Category",
            values="Applicants",
            hole=0.4
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data available.")

# 10. CHART 2 - LOAN DEFAULTS BY STATE

with c2:
    st.markdown("### Loan Defaults by State")

    default = filtered_accounts[
        filtered_accounts["Default_Flag"].fillna(0).eq(1)
    ]

    default = default.merge(
        customers[["Customer_ID", "State"]],
        on="Customer_ID",
        how="left"
    )

    chart = default.groupby("State").size().reset_index(name="Defaults")

    if not chart.empty:
        fig = px.bar(
            chart,
            x="Defaults",
            y="State",
            orientation="h",
            color="Defaults"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No default records available.")

# 11. CHART 3 - EMPLOYMENT STATUS

c3, c4 = st.columns(2)

with c3:
    st.markdown("### Total Loan Amount by Employment Status")

    chart = filtered_applications.groupby(
        "Employment_Status"
    )["Loan_Amount_Requested"].sum().reset_index()

    if not chart.empty:
        fig = px.bar(
            chart,
            x="Employment_Status",
            y="Loan_Amount_Requested",
            color="Employment_Status"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No employment data available.")

# 12. CHART 4 - EMI PAYMENT DISTRIBUTION

with c4:
    st.markdown("### EMI Payment Distribution")

    chart = filtered_repayments["Payment_Status"].value_counts().reset_index()
    chart.columns = ["Payment Status", "Records"]

    if not chart.empty:
        fig = px.treemap(
            chart,
            path=["Payment Status"],
            values="Records",
            color="Payment Status"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No EMI records available.")

# 13. CHART 5 - PAST DEFAULTERS

st.markdown("### Risk Classification of Past Defaulters")

past = filtered_scores.merge(
    filtered_applications[["Application_ID", "Risk_Category"]].drop_duplicates(),
    on="Application_ID",
    how="inner"
)

if "Previous_Loan_Defaults" in past.columns:
    chart = past.groupby("Risk_Category")[
        "Previous_Loan_Defaults"
    ].sum().reset_index()

    if not chart.empty:
        fig = px.bar(
            chart,
            x="Risk_Category",
            y="Previous_Loan_Defaults",
            color="Risk_Category"
        )
        st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Previous default information is unavailable.")

# 14. SQL RECORD VERIFICATION

st.markdown("## ✅ SQL Imported Records Verification")

verification = pd.DataFrame({
    "SQL Table": [
        "Customers",
        "Loan Applications",
        "Loan Accounts",
        "Credit Scores",
        "Repayment History"
    ],
    "Imported Records": [
        len(data["customers"]),
        len(data["applications"]),
        len(data["accounts"]),
        len(data["scores"]),
        len(data["repayments"])
    ]
})

st.dataframe(verification, use_container_width=True, hide_index=True)

# 15. DETAILED DATA TABS

st.markdown("## 📋 View Detailed Dashboard Data")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Customers",
    "Loan Applications",
    "Loan Accounts",
    "Credit Scores",
    "Repayment History"
])

with tab1:
    st.dataframe(filtered_customers, use_container_width=True)

with tab2:
    st.dataframe(filtered_applications, use_container_width=True)

with tab3:
    st.dataframe(filtered_accounts, use_container_width=True)

with tab4:
    st.dataframe(filtered_scores, use_container_width=True)

with tab5:
    st.dataframe(filtered_repayments, use_container_width=True)

st.success("ADFC Bank Analytics Dashboard Loaded Successfully!")
