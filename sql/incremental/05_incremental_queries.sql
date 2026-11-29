SELECT

    load_id,

    batch_id,

    batch_type,

    duration_seconds,

    status

FROM incremental.vw_incremental_performance

ORDER BY load_id;
SELECT

    load_id,

    batch_type,

    metrics -> 'customers' ->> 'inserted'
        AS inserted,

    metrics -> 'customers' ->> 'updated'
        AS updated,

    metrics -> 'customers' ->> 'unchanged'
        AS unchanged

FROM incremental.load_history

ORDER BY load_id;

SELECT

    load_id,

    batch_type,

    (metrics -> 'transactions'
        ->> 'input_rows')::BIGINT
        AS input_rows,

    (metrics -> 'transactions'
        ->> 'inserted')::BIGINT
        AS inserted,

    (metrics -> 'transactions'
        ->> 'updated')::BIGINT
        AS updated,

    ROUND(

        100.0 *

        (metrics -> 'transactions'
            ->> 'unchanged')::NUMERIC

        /

        NULLIF(

            (metrics -> 'transactions'
                ->> 'input_rows')::NUMERIC,

            0

        ),

        2

    ) AS skipped_write_percentage

FROM incremental.load_history

ORDER BY load_id;

SELECT

    customer_id,

    COUNT(*) AS total_versions,

    MIN(valid_from) AS first_observed,

    MAX(valid_from) AS last_change

FROM incremental.dim_customer_history

GROUP BY customer_id

HAVING COUNT(*) > 1

ORDER BY customer_id;

 SELECT

    load_id,

    COUNT(*) AS late_arrivals

FROM incremental.change_events

WHERE is_late_arrival = TRUE

GROUP BY load_id

ORDER BY load_id;

SELECT

    source_load_id,

    account_type,

    COUNT(*) AS total_accounts,

    SUM(current_balance) AS total_balance

FROM incremental.account_balance_history

GROUP BY

    source_load_id,

    account_type

ORDER BY

    source_load_id,

    account_type;