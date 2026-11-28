
WITH account_summary AS (

    SELECT
        f.branch_key,

        COUNT(*) AS total_accounts,

        COUNT(*) FILTER (
            WHERE a.account_status = 'Active'
        ) AS active_accounts,

        COALESCE(SUM(f.current_balance) FILTER (
            WHERE a.account_status = 'Active'
        ), 0) AS active_account_balance

    FROM warehouse.fact_account_snapshot f

    JOIN warehouse.dim_account a
        ON f.account_key = a.account_key

    GROUP BY f.branch_key

),

transaction_summary AS (

    SELECT
        branch_key,

        COUNT(*) AS total_transactions,

        COUNT(*) FILTER (
            WHERE transaction_status = 'Successful'
        ) AS successful_transactions,

        COALESCE(SUM(amount) FILTER (
            WHERE transaction_status = 'Successful'
        ), 0) AS transaction_volume,

        SUM(realized_amount) AS net_transaction_flow

    FROM warehouse.fact_transactions

    GROUP BY branch_key

),

loan_summary AS (

    SELECT
        f.branch_key,

        COUNT(*) AS total_loans,

        COUNT(*) FILTER (
            WHERE l.loan_status = 'Defaulted'
        ) AS defaulted_loans,

        SUM(f.principal_amount)
            AS total_loan_principal,

        SUM(f.total_realized_payments)
            AS total_realized_payments

    FROM warehouse.fact_loan_snapshot f

    JOIN warehouse.dim_loan l
        ON f.loan_key = l.loan_key

    GROUP BY f.branch_key

),

branch_metrics AS (

    SELECT

        b.branch_id,

        b.branch_name,

        b.district,

        b.province,

        (
            SELECT snapshot_date
            FROM warehouse.load_history
            ORDER BY load_id DESC
            LIMIT 1
        ) AS snapshot_date,

        COALESCE(a.total_accounts, 0)
            AS total_accounts,

        COALESCE(a.active_accounts, 0)
            AS active_accounts,

        COALESCE(a.active_account_balance, 0)
            AS active_account_balance,

        COALESCE(t.total_transactions, 0)
            AS total_transactions,

        COALESCE(t.successful_transactions, 0)
            AS successful_transactions,

        COALESCE(t.transaction_volume, 0)
            AS transaction_volume,

        COALESCE(t.net_transaction_flow, 0)
            AS net_transaction_flow,

        COALESCE(l.total_loans, 0)
            AS total_loans,

        COALESCE(l.defaulted_loans, 0)
            AS defaulted_loans,

        COALESCE(l.total_loan_principal, 0)
            AS total_loan_principal,

        COALESCE(l.total_realized_payments, 0)
            AS total_realized_payments

    FROM warehouse.dim_branch b

    JOIN silver.branches s
        ON b.branch_id = s.branch_id

    LEFT JOIN account_summary a
        ON b.branch_key = a.branch_key

    LEFT JOIN transaction_summary t
        ON b.branch_key = t.branch_key

    LEFT JOIN loan_summary l
        ON b.branch_key = l.branch_key

)

INSERT INTO gold.mart_branch_performance

SELECT

    branch_metrics.*,

    DENSE_RANK() OVER (
        ORDER BY active_account_balance DESC
    ) AS balance_rank,

    DENSE_RANK() OVER (
        ORDER BY transaction_volume DESC
    ) AS transaction_volume_rank

FROM branch_metrics;
