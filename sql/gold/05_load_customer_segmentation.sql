
WITH account_summary AS (

    SELECT

        f.customer_key,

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

    GROUP BY f.customer_key

),

transaction_summary AS (

    SELECT

        customer_key,

        COUNT(*) FILTER (
            WHERE transaction_status = 'Successful'
        ) AS successful_transactions,

        COALESCE(SUM(amount) FILTER (
            WHERE transaction_status = 'Successful'
        ), 0) AS transaction_volume

    FROM warehouse.fact_transactions

    GROUP BY customer_key

),

loan_summary AS (

    SELECT

        customer_key,

        COUNT(*) AS total_loans,

        SUM(principal_amount)
            AS total_loan_principal

    FROM warehouse.fact_loan_snapshot

    GROUP BY customer_key

),

customer_metrics AS (

    SELECT

        c.customer_id,

        (
            SELECT snapshot_date
            FROM warehouse.load_history
            ORDER BY load_id DESC
            LIMIT 1
        ) AS snapshot_date,

        c.age_group,

        c.city,

        c.customer_status,

        COALESCE(a.total_accounts, 0)
            AS total_accounts,

        COALESCE(a.active_accounts, 0)
            AS active_accounts,

        COALESCE(a.active_account_balance, 0)
            AS active_account_balance,

        COALESCE(t.successful_transactions, 0)
            AS successful_transactions,

        COALESCE(t.transaction_volume, 0)
            AS transaction_volume,

        COALESCE(l.total_loans, 0)
            AS total_loans,

        COALESCE(l.total_loan_principal, 0)
            AS total_loan_principal

    FROM warehouse.dim_customer c

    JOIN silver.customers s
        ON c.customer_id = s.customer_id

    LEFT JOIN account_summary a
        ON c.customer_key = a.customer_key

    LEFT JOIN transaction_summary t
        ON c.customer_key = t.customer_key

    LEFT JOIN loan_summary l
        ON c.customer_key = l.customer_key

)

INSERT INTO gold.mart_customer_segmentation

SELECT

    customer_metrics.*,

    CASE

        WHEN active_accounts = 0
            THEN 'No Active Account'

        WHEN active_account_balance < 10000
            THEN 'Low Balance'

        WHEN active_account_balance < 100000
            THEN 'Medium Balance'

        WHEN active_account_balance < 1000000
            THEN 'High Balance'

        ELSE 'Premium Balance'

    END AS customer_segment

FROM customer_metrics;
