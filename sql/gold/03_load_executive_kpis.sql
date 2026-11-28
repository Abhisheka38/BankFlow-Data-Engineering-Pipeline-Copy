
WITH source_snapshot AS (

    SELECT snapshot_date
    FROM warehouse.load_history
    ORDER BY load_id DESC
    LIMIT 1

),

customer_summary AS (

    SELECT
        COUNT(*) AS total_customers,

        COUNT(*) FILTER (
            WHERE c.customer_status = 'Active'
        ) AS active_customers

    FROM warehouse.dim_customer c

    JOIN silver.customers s
        ON c.customer_id = s.customer_id

),

branch_summary AS (

    SELECT COUNT(*) AS total_branches
    FROM silver.branches

),

account_summary AS (

    SELECT
        COUNT(*) AS total_accounts,

        COUNT(*) FILTER (
            WHERE a.account_status = 'Active'
        ) AS active_accounts,

        COALESCE(SUM(f.current_balance) FILTER (
            WHERE a.account_status = 'Active'
        ), 0) AS total_active_balance

    FROM warehouse.fact_account_snapshot f

    JOIN warehouse.dim_account a
        ON f.account_key = a.account_key

),

transaction_summary AS (

    SELECT
        COUNT(*) AS total_transactions,

        COUNT(*) FILTER (
            WHERE transaction_status = 'Successful'
        ) AS successful_transactions,

        COALESCE(SUM(amount) FILTER (
            WHERE transaction_status = 'Successful'
        ), 0) AS transaction_volume,

        COALESCE(SUM(realized_amount), 0)
            AS net_transaction_flow

    FROM warehouse.fact_transactions

),

loan_summary AS (

    SELECT
        COUNT(*) AS total_loans,

        COUNT(*) FILTER (
            WHERE l.loan_status = 'Active'
        ) AS active_loans,

        COUNT(*) FILTER (
            WHERE l.loan_status = 'Defaulted'
        ) AS defaulted_loans,

        COALESCE(SUM(f.principal_amount), 0)
            AS total_loan_principal

    FROM warehouse.fact_loan_snapshot f

    JOIN warehouse.dim_loan l
        ON f.loan_key = l.loan_key

),

payment_summary AS (

    SELECT
        COUNT(*) AS total_payments,

        COUNT(*) FILTER (
            WHERE payment_status = 'Paid'
        ) AS successful_payments,

        COALESCE(SUM(realized_payment_amount), 0)
            AS total_realized_payments

    FROM warehouse.fact_payments

)

INSERT INTO gold.mart_executive_kpis (

    snapshot_date,
    total_customers,
    active_customers,
    total_branches,
    total_accounts,
    active_accounts,
    total_active_balance,
    total_transactions,
    successful_transactions,
    transaction_volume,
    net_transaction_flow,
    transaction_success_rate,
    total_loans,
    active_loans,
    defaulted_loans,
    total_loan_principal,
    defaulted_loan_percentage,
    total_payments,
    successful_payments,
    total_realized_payments,
    payment_success_rate

)

SELECT

    s.snapshot_date,

    c.total_customers,

    c.active_customers,

    b.total_branches,

    a.total_accounts,

    a.active_accounts,

    a.total_active_balance,

    t.total_transactions,

    t.successful_transactions,

    t.transaction_volume,

    t.net_transaction_flow,

    ROUND(
        100.0 * t.successful_transactions
        / NULLIF(t.total_transactions, 0), 2
    ),

    l.total_loans,

    l.active_loans,

    l.defaulted_loans,

    l.total_loan_principal,

    ROUND(
        100.0 * l.defaulted_loans
        / NULLIF(l.total_loans, 0), 2
    ),

    p.total_payments,

    p.successful_payments,

    p.total_realized_payments,

    ROUND(
        100.0 * p.successful_payments
        / NULLIF(p.total_payments, 0), 2
    )

FROM source_snapshot s

CROSS JOIN customer_summary c

CROSS JOIN branch_summary b

CROSS JOIN account_summary a

CROSS JOIN transaction_summary t

CROSS JOIN loan_summary l

CROSS JOIN payment_summary p;
