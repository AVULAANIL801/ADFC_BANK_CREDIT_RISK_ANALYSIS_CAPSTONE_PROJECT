import os
import pandas as pd
import streamlit as st
import plotly.express as px
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="ADFC Bank Dashboard",
    page_icon="🏦",
    layout="wide"
)

# ---------- SQL CONNECTION ----------

user = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")
host = os.getenv("DB_HOST", "localhost")
port = os.getenv("DB_PORT", "3306")
database = os.getenv("DB_NAME", "adfc_bank")

engine = create_engine(
    f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
)


@st.cache_data
def load_data():
    tables = {
        "customers": "customers",
        "applications": "loan_applications",
        "accounts": "loan_accounts",
        "scores": "credit_scores",
        "repayments": "repayment_history"
    }

    data = {}

    for key, table in tables.items():
        data[key] = pd.read_sql(f"SELECT * FROM {table}", engine)

    return data


try:
    data = load_data()
except Exception as e:
    st.error("Could not load SQL data. Check your .env connection.")
    st.code(str(e))
    st.stop()

customers = data["customers"]
applications = data["applications"]
accounts = data["accounts"]
scores = data["scores"]
repayments = data["repayments"]


# ---------- CLEAN DATA ----------

for df in [customers, applications, accounts, scores, repayments]:
    df["Customer_ID"] = df["Customer_ID"].astype(str).str.strip().str.upper()

customers = customers.drop_duplicates(subset="Customer_ID")

customers["State"] = customers["State"].astype(str).str.strip().str.title()

applications["Risk_Category"] = (
    applications["Risk_Category"].astype(str).str.strip().str.title()
)
applications["Employment_Status"] = (
    applications["Employment_Status"].astype(str).str.strip().str.title()
)

repayments["Payment_Status"] = (
    repayments["Payment_Status"].astype(str).str.strip().str.title()
    .replace({"Partail": "Partial"})
)

status_text = accounts["Loan_Status"].astype(str).str.upper()
accounts["Is_Defaulted"] = (
    (accounts["Default_Flag"] == 1)
    | status_text.str.contains("DEFAULT")
    | status_text.str.contains("DEFAUT")
)


# ---------- DASHBOARD HEADER ----------

st.title("🏦 ADFC BANK")
st.subheader("Credit Risk and Financial Analytics Dashboard")

st.markdown("### 📊 Bank Performance Overview")


# ---------- KPI VALUES FROM SQL ----------

total_customers = customers["Customer_ID"].nunique()
total_applications = len(applications)
total_loans = accounts["Loan_ID"].nunique()
total_emi_records = len(repayments)
total_outstanding = accounts["Outstanding_Principal"].sum()
total_loan_amount = accounts["Principal_Amount"].sum()
average_score = scores["Credit_Score"].mean()


def money(value):
    return "₹{:,.0f}".format(value)


k1, k2, k3, k4 = st.columns(4)

k1.metric("Total Customers", f"{total_customers:,}")
k2.metric("Total Outstanding Amount", money(total_outstanding))
k3.metric("Total Applications", f"{total_applications:,}")
k4.metric("Average Credit Score", f"{average_score:.2f}")

k5, k6, k7 = st.columns(3)

k5.metric("Total Loans", f"{total_loans:,}")
k6.metric("Total Loan Amount", money(total_loan_amount))
k7.metric("Total EMI Records", f"{total_emi_records:,}")

st.caption(
    "KPI values are calculated from imported SQL records. "
    "Filters apply to charts and detailed data."
)


# ---------- TWO SLICERS ----------

st.markdown("### 🎛️ Dashboard Filters")

f1, f2 = st.columns(2)

state_options = sorted(customers["State"].dropna().unique())
risk_options = sorted(applications["Risk_Category"].dropna().unique())

with f1:
    selected_state = st.selectbox("State", ["All States"] + state_options)

with f2:
    selected_risk = st.selectbox("Risk Category", ["All Categories"] + risk_options)

filtered_customers = customers.copy()

if selected_state != "All States":
    filtered_customers = filtered_customers[
        filtered_customers["State"] == selected_state
    ]

if selected_risk != "All Categories":
    risk_ids = applications[
        applications["Risk_Category"] == selected_risk
    ]["Customer_ID"]
    filtered_customers = filtered_customers[
        filtered_customers["Customer_ID"].isin(risk_ids)
    ]

filtered_ids = filtered_customers["Customer_ID"]
no_filter = selected_state == "All States" and selected_risk == "All Categories"


def filter_table(df):
    if no_filter:
        return df
    return df[df["Customer_ID"].isin(filtered_ids)]


filtered_applications = filter_table(applications)
filtered_accounts = filter_table(accounts)
filtered_scores = filter_table(scores)
filtered_repayments = filter_table(repayments)


# ---------- CHARTS ----------import os
import pandas as pd
import streamlit as st
import plotly.express as px
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()
st.set_page_config(page_title="ADFC Bank", layout="wide")

colors = ["#5b3cc4", "#f59e0b", "#ec4899", "#14b8a6"]

# ---------- LOAD DATA FROM SQL ----------
engine = create_engine(
    f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@"
    f"{os.getenv('DB_HOST', 'localhost')}:{os.getenv('DB_PORT', '3306')}/"
    f"{os.getenv('DB_NAME', 'adfc_bank')}"
)

@st.cache_data
def load(table):
    return pd.read_sql(f"SELECT * FROM {table}", engine)

customers = load("customers").drop_duplicates("Customer_ID")
apps = load("loan_applications")
loans = load("loan_accounts")
scores = load("credit_scores")
repay = load("repayment_history")

# ---------- CLEAN ----------
apps["Risk_Category"] = apps["Risk_Category"].fillna("(Blank)").str.strip().str.title()
apps["Employment_Status"] = apps["Employment_Status"].fillna("(Blank)").str.strip().str.title()
customers["State"] = customers["State"].fillna("Unknown").str.strip().str.title()
repay["Payment_Status"] = repay["Payment_Status"].fillna("Unknown").str.strip().str.title()

# ---------- FILTERS (left side) ----------
st.sidebar.header("Filters")
emp = st.sidebar.multiselect("Employment Status", sorted(apps["Employment_Status"].unique()))
risk = st.sidebar.multiselect("Risk Category", sorted(apps["Risk_Category"].unique()))

if emp:
    apps = apps[apps["Employment_Status"].isin(emp)]
if risk:
    apps = apps[apps["Risk_Category"].isin(risk)]

loans = loans[loans["Application_ID"].isin(apps["Application_ID"])]
scores = scores[scores["Application_ID"].isin(apps["Application_ID"])]
repay = repay[repay["Loan_ID"].isin(loans["Loan_ID"])]

# ---------- TITLE ----------
st.title("🏦 ADFC BANK - Credit Risk and Financial Analytics Dashboard")

# ---------- KPI CARDS ----------
k = st.columns(7)
k[0].metric("Total Customers", f"{apps['Customer_ID'].nunique():,}")
k[1].metric("Outstanding Amount", f"{loans['Outstanding_Principal'].sum() / 1e9:.2f}bn")
k[2].metric("Total Applications", f"{len(apps):,}")
k[3].metric("Avg Credit Score", f"{scores['Credit_Score'].mean():.2f}")
k[4].metric("Total Loans", f"{len(loans):,}")
k[5].metric("Total Loan Amount", f"{loans['Principal_Amount'].sum() / 1e9:.2f}bn")
k[6].metric("Total EMI Records", f"{len(repay):,}")

# ---------- ROW 1 ----------
c1, c2, c3 = st.columns(3)

# 1. Applicants by risk category
risk_data = apps["Risk_Category"].value_counts().reset_index()
risk_data.columns = ["Risk", "Applicants"]
c1.subheader("Loan Applicants by Risk Category")
c1.plotly_chart(px.pie(risk_data, names="Risk", values="Applicants",
                       color_discrete_sequence=colors), use_container_width=True)

# 2. Past defaulters by risk category
past = (scores.merge(apps[["Application_ID", "Risk_Category"]], on="Application_ID")
        .groupby("Risk_Category")["Previous_Loan_Defaults"].sum().reset_index())
c2.subheader("Risk Classification of Past Defaulters")
c2.plotly_chart(px.bar(past, x="Risk_Category", y="Previous_Loan_Defaults",
                       color="Risk_Category", color_discrete_sequence=colors),
                use_container_width=True)

# 3. Loan defaults by state
defaults = (loans[loans["Default_Flag"] == 1]
            .merge(customers[["Customer_ID", "State"]], on="Customer_ID")
            .groupby("State").size().sort_values().tail(12).reset_index(name="Defaults"))
c3.subheader("Loan Defaults by State")
c3.plotly_chart(px.bar(defaults, x="Defaults", y="State", orientation="h",
                       color_discrete_sequence=["#5b3cc4"]), use_container_width=True)

# ---------- ROW 2 ----------
c4, c5 = st.columns(2)

# 4. Loan amount by employment
emp_data = apps.groupby("Employment_Status")["Loan_Amount_Requested"].sum().reset_index()
c4.subheader("Total Loan Amount by Employment Status")
c4.plotly_chart(px.bar(emp_data, x="Employment_Status", y="Loan_Amount_Requested",
                       color_discrete_sequence=["#ec4899"]), use_container_width=True)

# 5. EMI payment status
emi = repay["Payment_Status"].value_counts().reset_index()
emi.columns = ["Status", "Records"]
c5.subheader("EMI Payment Distribution by Status")
c5.plotly_chart(px.treemap(emi, path=["Status"], values="Records",
                           color="Status", color_discrete_sequence=colors),
                use_container_width=True)

st.markdown("## 📈 Credit Risk and Loan Analysis")

c1, c2 = st.columns(2)

with c1:
    st.markdown("### Loan Defaults by State")

    default_data = filtered_accounts[filtered_accounts["Is_Defaulted"]].merge(
        customers[["Customer_ID", "State"]],
        on="Customer_ID",
        how="left"
    )

    chart_data = (
        default_data.groupby("State").size()
        .sort_values(ascending=False)
        .reset_index(name="Defaults")
    )

    if chart_data.empty:
        st.info("No defaults for the selected filters.")
    else:
        st.bar_chart(chart_data.set_index("State"))

with c2:
    st.markdown("### 💼 Employment and Loan Amount")

    chart_data = (
        filtered_applications.groupby("Employment_Status")["Loan_Amount_Requested"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    chart_data.columns = ["Employment", "Loan Amount"]

    if chart_data.empty:
        st.info("No applications for the selected filters.")
    else:
        st.bar_chart(chart_data.set_index("Employment"))


c3, c4 = st.columns(2)

with c3:
    st.markdown("### Risk Category")

    risk_data = filtered_applications["Risk_Category"].value_counts().reset_index()
    risk_data.columns = ["Risk Category", "Applicants"]

    if risk_data.empty:
        st.info("No applicants for the selected filters.")
    else:
        fig = px.pie(
            risk_data,
            names="Risk Category",
            values="Applicants",
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        st.plotly_chart(fig, use_container_width=True)

with c4:
    st.markdown("### EMI Payment Distribution")

    emi_data = filtered_repayments["Payment_Status"].value_counts().reset_index()
    emi_data.columns = ["Payment Status", "Records"]

    if emi_data.empty:
        st.info("No EMI records for the selected filters.")
    else:
        fig = px.bar(
            emi_data,
            x="Payment Status",
            y="Records",
            color="Payment Status",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        st.plotly_chart(fig, use_container_width=True)


# ---------- SQL RECORD VERIFICATION ----------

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
        len(customers),
        len(applications),
        len(accounts),
        len(scores),
        len(repayments)
    ]
})

st.dataframe(verification, use_container_width=True)


# ---------- DETAILED DATA ----------

st.markdown("## 📋 View Detailed Dashboard Data")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Customers",
    "Loan Applications",
    "Loan Accounts",
    "Latest Credit Scores",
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
