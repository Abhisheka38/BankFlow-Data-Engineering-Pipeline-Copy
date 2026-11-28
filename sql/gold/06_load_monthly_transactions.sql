
WITH monthly_summary AS (

    SELECT

        DATE_TRUNC('month', d.full_date)::DATE
            AS month_start,

        COUNT(*) AS total_transactions,

        COUNT(*) FILTER (
            WHERE f.transaction_status = 'Successful'
        ) AS successful_transactions,

        COUNT(*) FILTER (
            WHERE f.transaction_status = 'Failed'
        ) AS failed_transactions,

        COUNT(*) FILTER (
            WHERE f.transaction_status = 'Pending'
        ) AS pending_transactions,

        COALESCE(SUM(f.amount) FILTER (
            WHERE f.transaction_status = 'Successful'
            AND f.transaction_type = 'Credit'
        ), 0) AS credit_volume,

        COALESCE(SUM(f.amount) FILTER (
            WHERE f.transaction_status = 'Successful'
            AND f.transaction_type = 'Debit'
        ), 0) AS debit_volume,

        COALESCE(SUM(f.amount) FILTER (
            WHERE f.transaction_status = 'Successful'
        ), 0) AS transaction_volume,

        SUM(f.realized_amount)
            AS net_transaction_flow

    FROM warehouse.fact_transactions f

    JOIN warehouse.dim_date d
        ON f.date_key = d.date_key

    GROUP BY 1

),

calendar_months AS (

    SELECT DISTINCT

        DATE_TRUNC('month', full_date)::DATE
            AS month_start

    FROM warehouse.dim_date

    WHERE full_date BETWEEN

        (SELECT MIN(month_start)
         FROM monthly_summary)

        AND

        (SELECT MAX(month_start)
         FROM monthly_summary)

),

complete_months AS (

    SELECT

        c.month_start,

        COALESCE(m.total_transactions, 0)
            AS total_transactions,

        COALESCE(m.successful_transactions, 0)
            AS successful_transactions,

        COALESCE(m.failed_transactions, 0)
            AS failed_transactions,

        COALESCE(m.pending_transactions, 0)
            AS pending_transactions,

        COALESCE(m.credit_volume, 0)
            AS credit_volume,

        COALESCE(m.debit_volume, 0)
            AS debit_volume,

        COALESCE(m.transaction_volume, 0)
            AS transaction_volume,

        COALESCE(m.net_transaction_flow, 0)
            AS net_transaction_flow

    FROM calendar_months c

    LEFT JOIN monthly_summary m
        ON c.month_start = m.month_start

),

monthly_growth AS (

    SELECT

        *,

        LAG(transaction_volume) OVER (
            ORDER BY month_start
        ) AS previous_month_volume

    FROM complete_months

)

INSERT INTO gold.mart_monthly_transactions

SELECT

    month_start,

    EXTRACT(YEAR FROM month_start)::INTEGER,

    EXTRACT(MONTH FROM month_start)::SMALLINT,

    TO_CHAR(month_start, 'FMMonth'),

    total_transactions,

    successful_transactions,

    failed_transactions,

    pending_transactions,

    credit_volume,

    debit_volume,

    transaction_volume,

    net_transaction_flow,

    ROUND(
        transaction_volume
        / NULLIF(successful_transactions, 0), 2
    ),

    ROUND(
        100.0 * successful_transactions
        / NULLIF(total_transactions, 0), 2
    ),

    previous_month_volume,

    ROUND(

        100.0 *
        (transaction_volume - previous_month_volume)
        / NULLIF(previous_month_volume, 0),

        2

    )

FROM monthly_growth;
