create database adfc_bank;
use adfc_bank;

# CHECKING TOTAL RECORDS:
select count(*) from customers;
select count(*) from loan_applications;
select count(*) from loan_accounts;
select count(*) from credit_scores;
select count(*) from repayment_history;

# TAKING BACK UP OF ALL THE TABLES:
create table customers_backup as select * from customers;
create table applications_backup as select * from loan_applications;
create table accounts_backup as select * from loan_accounts;
create table scores_backup as select * from credit_scores;
create table repayments_backup as select * from repayment_history;

# REMOVING UNWANTED SPACES:

set sql_safe_updates=0;
update customers
set customer_name = trim(customer_name),
city = trim(city),
state = trim(state);

update loan_applications
set loan_type = trim(loan_type),
loan_purpose = trim(loan_purpose),
application_status = trim(application_status);

update loan_accounts
set loan_status = trim(loan_status);

update credit_scores
set credit_rating = trim(credit_rating);

update repayment_history
set payment_status = trim(payment_status);

# CONVERTING EMPTY TEXT INTO NULL:

update customers set customer_name = null
where trim(customer_name) = '';

update loan_applications set rejection_reason = null
where trim(rejection_reason) = '';

update credit_scores set credit_rating = null
where trim(credit_rating) = '';

update repayment_history set payment_date = null
where trim(payment_date) = '';

# STANDARDIZING THE CREDIT RATINGS:

update credit_scores
set credit_rating = 'Excellent'
where upper(credit_rating) = 'EXCELLENT';

update credit_scores
set credit_rating = 'Good'
where upper(credit_rating) = 'GOOD';

update credit_scores
set credit_rating = 'Fair'
where upper(credit_rating) = 'FAIR';

update credit_scores
set credit_rating = 'Poor'
where upper(credit_rating) = 'POOR';

#STANDARDIZING THE REPAYMENT STATUS:

update repayment_history
set payment_status = 'Paid On Time'
where lower(payment_status) = 'paid on time';

update repayment_history
set payment_status = 'Paid Late'
where lower(payment_status) = 'paid late';

update repayment_history
set payment_status = 'Partial'
where lower(payment_status) = 'partial';

update repayment_history
set payment_status = 'Missed'
where lower(payment_status) = 'missed';

# STANDARDIZING THE DATE FORMAT:

update customers
set customer_since = replace(customer_since,' 00:00','');

update loan_applications
set application_date = replace(application_date,' 00:00','');

update loan_accounts
set loan_approval_date = replace(loan_approval_date,' 00:00','');

update loan_accounts
set loan_disbursement_date = replace(loan_disbursement_date,' 00:00','');

update loan_accounts
set loan_closure_date = replace(loan_closure_date,' 00:00','');

update credit_scores
set credit_check_date = replace(credit_check_date,' 00:00','');

update repayment_history
set emi_due_date = replace(emi_due_date,' 00:00','');

update repayment_history
set payment_date = replace(payment_date,' 00:00','');

# CHECKING MISSING VALUES:

select * from customers
where customer_name is null or age is null;

select * from loan_applications
where application_date is null
or loan_amount_requested is null;

select * from loan_accounts
where principal_amount is null
or monthly_emi is null;

select * from credit_scores
where credit_score is null
or credit_rating is null;

select * from repayment_history
where emi_amount is null
or payment_status is null;

# CHECKING DUPLICATE IDS:

select customer_id, count(*)
from customers
group by customer_id
having count(*) > 1;

select application_id, count(*)
from loan_applications
group by application_id
having count(*) > 1;

select loan_id, count(*)
from loan_accounts
group by loan_id
having count(*) > 1;

select credit_record_id, count(*)
from credit_scores
group by credit_record_id
having count(*) > 1;

select repayment_id, count(*)
from repayment_history
group by repayment_id
having count(*) > 1;

# CHECKING INCORRECT VALUES AND OUTLIERS:

#1.Customers
select * from customers
where age < 18 or age > 100
or monthly_income < 0;

#2.Loan applications:
select * from loan_applications
where loan_amount_requested <= 0
or loan_tenure_months <= 0
or interest_rate < 0;

#3.Loan accounts:
select * from loan_accounts
where principal_amount <= 0
or monthly_emi < 0
or outstanding_principal < 0;

#4.Credit scores
select * from credit_scores
where credit_score < 300
or credit_score > 900
or credit_utilization < 0
or credit_utilization > 1;

#5.Repayment history
select * from repayment_history
where emi_amount < 0
or principal_paid < 0
or interest_paid < 0
or outstanding_balance < 0;

# CHECKING CUSTOMER RELATIONSHIPS:

# Check whether loan applications have matching customers:
select loan_applications.customer_id
from loan_applications
left join customers
on loan_applications.customer_id = customers.customer_id
where customers.customer_id is null;

# Check whether loan accounts have matching customers
select loan_accounts.customer_id
from loan_accounts
left join customers
on loan_accounts.customer_id = customers.customer_id
where customers.customer_id is null;

# Check whether loan accounts have matching applications
select loan_accounts.application_id
from loan_accounts
left join loan_applications
on loan_accounts.application_id = loan_applications.application_id
where loan_applications.application_id is null;

# Check whether credit scores have matching applications
select credit_scores.application_id
from credit_scores
left join loan_applications
on credit_scores.application_id = loan_applications.application_id
where loan_applications.application_id is null;

# Check whether repayments have matching loans:
select repayment_history.loan_id
from repayment_history
left join loan_accounts
on repayment_history.loan_id = loan_accounts.loan_id
where loan_accounts.loan_id is null;

# CHECKING PAYMENT DATES:
select *
from repayment_history
where str_to_date(payment_date,'%d-%m-%Y')
< str_to_date(emi_due_date,'%d-%m-%Y');

# CHECKING FINAL RECORD COUNT:
select count(*) from customers;
select count(*) from loan_applications;
select count(*) from loan_accounts;
select count(*) from credit_scores;
select count(*) from repayment_history;