CREATE TABLE IF NOT EXISTS incremental.load_history (

    load_id BIGINT
        GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    batch_id TEXT NOT NULL UNIQUE,

    source_silver_load_id BIGINT NOT NULL
        REFERENCES silver.load_history(load_id),

    batch_type VARCHAR(20) NOT NULL,

    started_at TIMESTAMPTZ NOT NULL
        DEFAULT clock_timestamp(),

    completed_at TIMESTAMPTZ,

    metrics JSONB NOT NULL
        DEFAULT '{}'::JSONB,

    status VARCHAR(20) NOT NULL
        DEFAULT 'running',

    CHECK (
        batch_type IN ('baseline', 'simulation')
    ),

    CHECK (
        status IN ('running', 'success')
    )

);

CREATE TABLE IF NOT EXISTS incremental.customers (

    customer_id VARCHAR(20) PRIMARY KEY,

    payload JSONB NOT NULL,

    record_hash CHAR(64) NOT NULL,

    first_loaded_at TIMESTAMPTZ NOT NULL,

    last_modified_at TIMESTAMPTZ NOT NULL,

    last_load_id BIGINT NOT NULL
        REFERENCES incremental.load_history(load_id),

    CHECK (
        payload ->> 'customer_id' = customer_id
    )

);

CREATE TABLE IF NOT EXISTS incremental.transactions (

    transaction_id VARCHAR(20) PRIMARY KEY,

    transaction_timestamp TIMESTAMP NOT NULL,

    payload JSONB NOT NULL,

    record_hash CHAR(64) NOT NULL,

    first_loaded_at TIMESTAMPTZ NOT NULL,

    last_modified_at TIMESTAMPTZ NOT NULL,

    last_load_id BIGINT NOT NULL
        REFERENCES incremental.load_history(load_id),

    CHECK (
        payload ->> 'transaction_id' = transaction_id
    )

);

CREATE TABLE IF NOT EXISTS
incremental.dim_customer_history (

    customer_history_key BIGINT
        GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    customer_id VARCHAR(20) NOT NULL,

    version_number INTEGER NOT NULL,

    payload JSONB NOT NULL,

    record_hash CHAR(64) NOT NULL,

    valid_from TIMESTAMPTZ NOT NULL,

    valid_to TIMESTAMPTZ,

    is_current BOOLEAN NOT NULL DEFAULT TRUE,

    source_load_id BIGINT NOT NULL
        REFERENCES incremental.load_history(load_id),

    UNIQUE (customer_id, version_number),

    CHECK (version_number >= 1),

    CHECK (
        valid_to IS NULL
        OR valid_to > valid_from
    ),

    CHECK (
        (is_current = TRUE AND valid_to IS NULL)

        OR

        (is_current = FALSE AND valid_to IS NOT NULL)
    )

);

CREATE TABLE IF NOT EXISTS
incremental.account_balance_history (

    account_id VARCHAR(20) NOT NULL,

    snapshot_timestamp TIMESTAMPTZ NOT NULL,

    customer_id VARCHAR(20) NOT NULL,

    branch_id VARCHAR(20) NOT NULL,

    account_type VARCHAR(50) NOT NULL,

    account_status VARCHAR(30) NOT NULL,

    current_balance NUMERIC(18,2) NOT NULL,

    source_load_id BIGINT NOT NULL
        REFERENCES incremental.load_history(load_id),

    PRIMARY KEY (account_id, source_load_id),

    CHECK (current_balance >= 0)

);

CREATE TABLE IF NOT EXISTS incremental.change_events (

    event_id BIGINT
        GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    load_id BIGINT NOT NULL
        REFERENCES incremental.load_history(load_id),

    dataset_name VARCHAR(30) NOT NULL,

    record_id VARCHAR(20) NOT NULL,

    operation VARCHAR(10) NOT NULL,

    old_hash CHAR(64),

    new_hash CHAR(64) NOT NULL,

    event_timestamp TIMESTAMPTZ NOT NULL,

    is_late_arrival BOOLEAN NOT NULL DEFAULT FALSE,

    UNIQUE (load_id, dataset_name, record_id),

    CHECK (
        dataset_name IN ('customers', 'transactions')
    ),

    CHECK (
        operation IN ('INSERT', 'UPDATE')
    ),

    CHECK (
        (operation = 'INSERT' AND old_hash IS NULL)

        OR

        (
            operation = 'UPDATE'
            AND old_hash IS NOT NULL
            AND old_hash <> new_hash
        )
    )

);

CREATE TABLE IF NOT EXISTS
incremental.pipeline_watermarks (

    dataset_name VARCHAR(30) PRIMARY KEY,

    last_batch_id TEXT NOT NULL,

    last_source_silver_load_id BIGINT NOT NULL,

    last_event_timestamp TIMESTAMP,

    last_successful_load_id BIGINT NOT NULL
        REFERENCES incremental.load_history(load_id),

    updated_at TIMESTAMPTZ NOT NULL

);


