CREATE TABLE IF NOT EXISTS gold.mart_executive_kpis (

    snapshot_date DATE PRIMARY KEY,

    total_customers BIGINT NOT NULL,

    active_customers BIGINT NOT NULL,

    total_branches BIGINT NOT NULL,

    total_accounts BIGINT NOT NULL,

    active_accounts BIGINT NOT NULL,

    total_active_balance NUMERIC(24,2) NOT NULL,

    total_transactions BIGINT NOT NULL,

    successful_transactions BIGINT NOT NULL,

    transaction_volume NUMERIC(24,2) NOT NULL,

    net_transaction_flow NUMERIC(24,2) NOT NULL,

    transaction_success_rate NUMERIC(7,2),

    total_loans BIGINT NOT NULL,

    active_loans BIGINT NOT NULL,

    defaulted_loans BIGINT NOT NULL,

    total_loan_principal NUMERIC(24,2) NOT NULL,

    defaulted_loan_percentage NUMERIC(7,2),

    total_payments BIGINT NOT NULL,

    successful_payments BIGINT NOT NULL,

    total_realized_payments NUMERIC(24,2) NOT NULL,

    payment_success_rate NUMERIC(7,2),

    CHECK (active_customers BETWEEN 0 AND total_customers),

    CHECK (active_accounts BETWEEN 0 AND total_accounts),

    CHECK (
        successful_transactions
        BETWEEN 0 AND total_transactions
    ),

    CHECK (
        successful_payments
        BETWEEN 0 AND total_payments
    ),

    CHECK (active_loans BETWEEN 0 AND total_loans),

    CHECK (defaulted_loans BETWEEN 0 AND total_loans),

    CHECK (transaction_success_rate BETWEEN 0 AND 100),

    CHECK (defaulted_loan_percentage BETWEEN 0 AND 100),

    CHECK (payment_success_rate BETWEEN 0 AND 100)

);

CREATE TABLE IF NOT EXISTS gold.mart_branch_performance (

    branch_id VARCHAR(20) PRIMARY KEY,

    branch_name VARCHAR(150) NOT NULL,

    district VARCHAR(100) NOT NULL,

    province VARCHAR(100) NOT NULL,

    snapshot_date DATE NOT NULL,

    total_accounts BIGINT NOT NULL,

    active_accounts BIGINT NOT NULL,

    active_account_balance NUMERIC(24,2) NOT NULL,

    total_transactions BIGINT NOT NULL,

    successful_transactions BIGINT NOT NULL,

    transaction_volume NUMERIC(24,2) NOT NULL,

    net_transaction_flow NUMERIC(24,2) NOT NULL,

    total_loans BIGINT NOT NULL,

    defaulted_loans BIGINT NOT NULL,

    total_loan_principal NUMERIC(24,2) NOT NULL,

    total_realized_payments NUMERIC(24,2) NOT NULL,

    balance_rank BIGINT NOT NULL,

    transaction_volume_rank BIGINT NOT NULL

);

CREATE TABLE IF NOT EXISTS gold.mart_customer_segmentation (

    customer_id VARCHAR(20) PRIMARY KEY,

    snapshot_date DATE NOT NULL,

    age_group VARCHAR(30) NOT NULL,

    city VARCHAR(100),

    customer_status VARCHAR(30) NOT NULL,

    total_accounts BIGINT NOT NULL,

    active_accounts BIGINT NOT NULL,

    active_account_balance NUMERIC(24,2) NOT NULL,

    successful_transactions BIGINT NOT NULL,

    transaction_volume NUMERIC(24,2) NOT NULL,

    total_loans BIGINT NOT NULL,

    total_loan_principal NUMERIC(24,2) NOT NULL,

    customer_segment VARCHAR(30) NOT NULL,

    CHECK (
        customer_segment IN (
            'No Active Account',
            'Low Balance',
            'Medium Balance',
            'High Balance',
            'Premium Balance'
        )
    )

);

CREATE TABLE IF NOT EXISTS gold.mart_monthly_transactions (

    month_start DATE PRIMARY KEY,

    calendar_year INTEGER NOT NULL,

    month_number SMALLINT NOT NULL,

    month_name VARCHAR(15) NOT NULL,

    total_transactions BIGINT NOT NULL,

    successful_transactions BIGINT NOT NULL,

    failed_transactions BIGINT NOT NULL,

    pending_transactions BIGINT NOT NULL,

    credit_volume NUMERIC(24,2) NOT NULL,

    debit_volume NUMERIC(24,2) NOT NULL,

    transaction_volume NUMERIC(24,2) NOT NULL,

    net_transaction_flow NUMERIC(24,2) NOT NULL,

    average_transaction_amount NUMERIC(24,2),

    transaction_success_rate NUMERIC(7,2),

    previous_month_volume NUMERIC(24,2),

    month_over_month_growth_pct NUMERIC(24,2),

    CHECK (month_number BETWEEN 1 AND 12),

    CHECK (
        total_transactions =
        successful_transactions +
        failed_transactions +
        pending_transactions
    ),

    CHECK (
        transaction_volume =
        credit_volume + debit_volume
    ),

    CHECK (
        net_transaction_flow =
        credit_volume - debit_volume
    ),

    CHECK (transaction_success_rate BETWEEN 0 AND 100)

);

CREATE TABLE IF NOT EXISTS gold.mart_loan_portfolio (

    branch_id VARCHAR(20) NOT NULL,

    branch_name VARCHAR(150) NOT NULL,

    province VARCHAR(100) NOT NULL,

    loan_type VARCHAR(50) NOT NULL,

    snapshot_date DATE NOT NULL,

    total_loans BIGINT NOT NULL,

    active_loans BIGINT NOT NULL,

    closed_loans BIGINT NOT NULL,

    defaulted_loans BIGINT NOT NULL,

    total_loan_principal NUMERIC(24,2) NOT NULL,

    defaulted_loan_principal NUMERIC(24,2) NOT NULL,

    average_interest_rate NUMERIC(7,2),

    total_realized_payments NUMERIC(24,2) NOT NULL,

    defaulted_loan_percentage NUMERIC(7,2),

    PRIMARY KEY (branch_id, loan_type),

    CHECK (
        total_loans =
        active_loans + closed_loans + defaulted_loans
    ),

    CHECK (defaulted_loan_percentage BETWEEN 0 AND 100)

);

CREATE TABLE IF NOT EXISTS gold.mart_account_portfolio (

    branch_id VARCHAR(20) NOT NULL,

    branch_name VARCHAR(150) NOT NULL,

    province VARCHAR(100) NOT NULL,

    account_type VARCHAR(50) NOT NULL,

    snapshot_date DATE NOT NULL,

    total_accounts BIGINT NOT NULL,

    active_accounts BIGINT NOT NULL,

    inactive_accounts BIGINT NOT NULL,

    closed_accounts BIGINT NOT NULL,

    total_balance NUMERIC(24,2) NOT NULL,

    active_account_balance NUMERIC(24,2) NOT NULL,

    average_active_balance NUMERIC(24,2),

    PRIMARY KEY (branch_id, account_type),

    CHECK (
        total_accounts =
        active_accounts +
        inactive_accounts +
        closed_accounts
    )

);

CREATE TABLE IF NOT EXISTS gold.mart_monthly_payments (

    month_start DATE PRIMARY KEY,

    calendar_year INTEGER NOT NULL,

    month_number SMALLINT NOT NULL,

    month_name VARCHAR(15) NOT NULL,

    total_payments BIGINT NOT NULL,

    successful_payments BIGINT NOT NULL,

    failed_payments BIGINT NOT NULL,

    pending_payments BIGINT NOT NULL,

    total_realized_payments NUMERIC(24,2) NOT NULL,

    average_realized_payment NUMERIC(24,2),

    payment_success_rate NUMERIC(7,2),

    CHECK (
        total_payments =
        successful_payments +
        failed_payments +
        pending_payments
    ),

    CHECK (month_number BETWEEN 1 AND 12),

    CHECK (payment_success_rate BETWEEN 0 AND 100)

);

CREATE TABLE IF NOT EXISTS gold.load_history (

    load_id BIGINT
        GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    source_warehouse_load_id BIGINT NOT NULL
        REFERENCES warehouse.load_history(load_id),

    source_silver_load_id BIGINT NOT NULL
        REFERENCES silver.load_history(load_id),

    source_silver_batch TEXT NOT NULL,

    snapshot_date DATE NOT NULL,

    loaded_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    mart_counts JSONB NOT NULL,

    total_records BIGINT NOT NULL,

    status VARCHAR(20) NOT NULL
        DEFAULT 'success',

    CHECK (status = 'success'),

    CHECK (total_records >= 0)

);
