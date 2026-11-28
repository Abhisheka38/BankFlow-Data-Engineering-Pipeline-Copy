
INSERT INTO gold.mart_account_portfolio

SELECT

    b.branch_id,

    b.branch_name,

    b.province,

    a.account_type,

    d.full_date AS snapshot_date,

    COUNT(*) AS total_accounts,

    COUNT(*) FILTER (
        WHERE a.account_status = 'Active'
    ) AS active_accounts,

    COUNT(*) FILTER (
        WHERE a.account_status = 'Inactive'
    ) AS inactive_accounts,

    COUNT(*) FILTER (
        WHERE a.account_status = 'Closed'
    ) AS closed_accounts,

    SUM(f.current_balance)
        AS total_balance,

    COALESCE(SUM(f.current_balance) FILTER (
        WHERE a.account_status = 'Active'
    ), 0) AS active_account_balance,

    ROUND(

        AVG(f.current_balance) FILTER (
            WHERE a.account_status = 'Active'
        ),

        2

    ) AS average_active_balance

FROM warehouse.fact_account_snapshot f

JOIN warehouse.dim_branch b
    ON f.branch_key = b.branch_key

JOIN warehouse.dim_account a
    ON f.account_key = a.account_key

JOIN warehouse.dim_date d
    ON f.date_key = d.date_key

GROUP BY

    b.branch_id,

    b.branch_name,

    b.province,

    a.account_type,

    d.full_date;
