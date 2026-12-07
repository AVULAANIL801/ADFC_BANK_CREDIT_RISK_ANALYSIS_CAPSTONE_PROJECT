# ADFC Bank Credit Risk Analysis using SQL and Python

## Project Overview
This project analyses loan, customer, credit score and repayment data of ADFC Bank to understand credit risk. The raw data was imported from CSV files into SQL, cleaned in SQL, and then analysed and visualised in Python.

## Workflow
1. **Raw data (CSV):** five CSV datasets (customers, credit scores, loan applications, loan accounts, repayment history).
2. **Import to SQL:** the CSV files were loaded into MySQL tables.
3. **Data cleaning in SQL:** spelling mistakes, inconsistent values, blanks and duplicate records were cleaned.
4. **Analysis in Python:** the cleaned SQL data was read into Python (pandas) to answer 15 business questions.
5. **Dashboard in Python:** an interactive dashboard was built with Streamlit and Plotly.

## Tools Used
- SQL (MySQL)
- Python (pandas, SQLAlchemy, PyMySQL)
- Streamlit and Plotly (dashboard)
- VS Code and GitHub

## Datasets
| Table | Description |
|---|---|
| customers | Customer details such as state, employment and income |
| loan_applications | Loan type, amount requested, purpose and risk category |
| loan_accounts | Approved loans, outstanding principal and default status |
| credit_scores | Credit score, rating and previous loan defaults |
| repayment_history | EMI payment records and payment status |

## Business Questions Answered
- How many customers have taken loans?
- Which loan type is most preferred?
- Which states have the most loan customers and the most defaults?
- Which employment category takes the highest loan amount?
- What are the main reasons for loan applications?
- How are applicants spread across High, Medium and Low risk?
- How do credit score and debt-to-income ratio relate to risk and loan type?
- How many EMI payments are on time, late, partial or missed?
- What is the total outstanding loan amount?
- How do defaults vary by credit rating?

## Dashboard
The dashboard shows KPIs (total customers, applications, loans, loan amount, outstanding amount, average credit score, EMI records), with State and Risk Category filters and charts for defaults by state, loan amount by employment, risk category and EMI payment status.

Run it with:
```
streamlit run app.py
```

## Project Structure
```
ADFC_BANK_CREDIT_RISK_ANALYSIS_USING_SQL_AND_PYTHON
|-- data/        raw CSV files
|-- sql/         table creation and cleaning queries
|-- python/      analysis script and dashboard
|-- README.md
```

## Author
Anil Avula
