CREATE OR REPLACE VIEW gold.vw_executive_kpis AS

SELECT *
FROM gold.mart_executive_kpis;


CREATE OR REPLACE VIEW gold.vw_branch_performance AS

SELECT *
FROM gold.mart_branch_performance;


CREATE OR REPLACE VIEW gold.vw_customer_segmentation AS

SELECT

    snapshot_date,

    customer_segment,

    age_group,

    COUNT(*) AS total_customers,

    SUM(total_accounts) AS total_accounts,

    SUM(active_accounts) AS active_accounts,

    SUM(active_account_balance)
        AS active_account_balance,

    SUM(successful_transactions)
        AS successful_transactions,

    SUM(transaction_volume)
        AS transaction_volume,

    SUM(total_loans)
        AS total_loans,

    SUM(total_loan_principal)
        AS total_loan_principal

FROM gold.mart_customer_segmentation

GROUP BY

    snapshot_date,

    customer_segment,

    age_group;


CREATE OR REPLACE VIEW gold.vw_monthly_transactions AS

SELECT *
FROM gold.mart_monthly_transactions;


CREATE OR REPLACE VIEW gold.vw_loan_portfolio AS

SELECT *
FROM gold.mart_loan_portfolio;


CREATE OR REPLACE VIEW gold.vw_account_portfolio AS

SELECT *
FROM gold.mart_account_portfolio;


CREATE OR REPLACE VIEW gold.vw_monthly_payments AS

SELECT *
FROM gold.mart_monthly_payments;