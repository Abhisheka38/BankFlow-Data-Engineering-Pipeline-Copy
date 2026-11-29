CREATE UNIQUE INDEX IF NOT EXISTS
idx_customer_history_current

ON incremental.dim_customer_history(customer_id)

WHERE is_current = TRUE;


CREATE INDEX IF NOT EXISTS
idx_customer_history_validity

ON incremental.dim_customer_history(
    customer_id,
    valid_from,
    valid_to
);


CREATE INDEX IF NOT EXISTS
idx_incremental_transaction_timestamp

ON incremental.transactions(
    transaction_timestamp
);


CREATE INDEX IF NOT EXISTS
idx_change_events_dataset

ON incremental.change_events(
    dataset_name,
    operation
);


CREATE INDEX IF NOT EXISTS
idx_change_events_timestamp

ON incremental.change_events(
    event_timestamp
);


CREATE INDEX IF NOT EXISTS
idx_account_history_timestamp

ON incremental.account_balance_history(
    snapshot_timestamp
);


CREATE INDEX IF NOT EXISTS
idx_account_history_customer

ON incremental.account_balance_history(
    customer_id
);

