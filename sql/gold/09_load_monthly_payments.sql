
WITH monthly_summary AS (

    SELECT

        DATE_TRUNC('month', d.full_date)::DATE
            AS month_start,

        COUNT(*) AS total_payments,

        COUNT(*) FILTER (
            WHERE f.payment_status = 'Paid'
        ) AS successful_payments,

        COUNT(*) FILTER (
            WHERE f.payment_status = 'Failed'
        ) AS failed_payments,

        COUNT(*) FILTER (
            WHERE f.payment_status = 'Pending'
        ) AS pending_payments,

        SUM(f.realized_payment_amount)
            AS total_realized_payments

    FROM warehouse.fact_payments f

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

        COALESCE(m.total_payments, 0)
            AS total_payments,

        COALESCE(m.successful_payments, 0)
            AS successful_payments,

        COALESCE(m.failed_payments, 0)
            AS failed_payments,

        COALESCE(m.pending_payments, 0)
            AS pending_payments,

        COALESCE(m.total_realized_payments, 0)
            AS total_realized_payments

    FROM calendar_months c

    LEFT JOIN monthly_summary m
        ON c.month_start = m.month_start

)

INSERT INTO gold.mart_monthly_payments

SELECT

    month_start,

    EXTRACT(YEAR FROM month_start)::INTEGER,

    EXTRACT(MONTH FROM month_start)::SMALLINT,

    TO_CHAR(month_start, 'FMMonth'),

    total_payments,

    successful_payments,

    failed_payments,

    pending_payments,

    total_realized_payments,

    ROUND(

        total_realized_payments
        / NULLIF(successful_payments, 0),

        2

    ),

    ROUND(

        100.0 * successful_payments
        / NULLIF(total_payments, 0),

        2

    )

FROM complete_months;
