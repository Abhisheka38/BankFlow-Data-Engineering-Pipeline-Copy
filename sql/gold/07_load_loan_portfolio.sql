
INSERT INTO gold.mart_loan_portfolio

SELECT

    b.branch_id,

    b.branch_name,

    b.province,

    l.loan_type,

    d.full_date AS snapshot_date,

    COUNT(*) AS total_loans,

    COUNT(*) FILTER (
        WHERE l.loan_status = 'Active'
    ) AS active_loans,

    COUNT(*) FILTER (
        WHERE l.loan_status = 'Closed'
    ) AS closed_loans,

    COUNT(*) FILTER (
        WHERE l.loan_status = 'Defaulted'
    ) AS defaulted_loans,

    SUM(f.principal_amount)
        AS total_loan_principal,

    COALESCE(SUM(f.principal_amount) FILTER (
        WHERE l.loan_status = 'Defaulted'
    ), 0) AS defaulted_loan_principal,

    ROUND(
        AVG(f.annual_interest_rate), 2
    ) AS average_interest_rate,

    SUM(f.total_realized_payments)
        AS total_realized_payments,

    ROUND(

        100.0 * COUNT(*) FILTER (
            WHERE l.loan_status = 'Defaulted'
        )

        / NULLIF(COUNT(*), 0),

        2

    ) AS defaulted_loan_percentage

FROM warehouse.fact_loan_snapshot f

JOIN warehouse.dim_branch b
    ON f.branch_key = b.branch_key

JOIN warehouse.dim_loan l
    ON f.loan_key = l.loan_key

JOIN warehouse.dim_date d
    ON f.date_key = d.date_key

GROUP BY

    b.branch_id,

    b.branch_name,

    b.province,

    l.loan_type,

    d.full_date;
