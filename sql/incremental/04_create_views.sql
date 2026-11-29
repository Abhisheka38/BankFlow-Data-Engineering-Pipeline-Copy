CREATE OR REPLACE VIEW
incremental.vw_current_customers AS

SELECT

    customer_id,

    payload ->> 'full_name' AS full_name,

    payload ->> 'city' AS city,

    payload ->> 'occupation' AS occupation,

    payload ->> 'customer_status'
        AS customer_status,

    first_loaded_at,

    last_modified_at

FROM incremental.customers;


CREATE OR REPLACE VIEW
incremental.vw_customer_history AS

SELECT

    customer_history_key,

    customer_id,

    version_number,

    payload ->> 'city' AS city,

    payload ->> 'occupation' AS occupation,

    payload ->> 'customer_status'
        AS customer_status,

    valid_from,

    valid_to,

    is_current

FROM incremental.dim_customer_history;


CREATE OR REPLACE VIEW
incremental.vw_transaction_changes AS

SELECT

    event_id,

    load_id,

    record_id AS transaction_id,

    operation,

    old_hash,

    new_hash,

    event_timestamp,

    is_late_arrival

FROM incremental.change_events

WHERE dataset_name = 'transactions';


CREATE OR REPLACE VIEW
incremental.vw_incremental_performance AS

SELECT

    load_id,

    batch_id,

    batch_type,

    started_at,

    completed_at,

    ROUND(

        EXTRACT(
            EPOCH FROM completed_at - started_at
        ),

        3

    ) AS duration_seconds,

    metrics,

    status

FROM incremental.load_history;