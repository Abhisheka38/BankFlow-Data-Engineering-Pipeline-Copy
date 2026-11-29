# Day 8 – Incremental Data Loading, Change Detection and CDC

## Objective

Implement an isolated incremental data processing module for BankFlow that identifies new and modified banking records, reduces unnecessary target writes, preserves customer history and maintains processing checkpoints.

## Technologies Used

- Python
- PostgreSQL
- SQLAlchemy
- Psycopg
- SHA-256 hashing
- JSONB
- Pytest
- DBeaver

## Incremental Architecture

Validated PostgreSQL Silver Snapshot → Record Hashing → Change Detection → PostgreSQL UPSERT → Historical Data Management → Validation and Commit

The incremental module is implemented in a separate PostgreSQL schema to protect the existing Silver, Analytics, Warehouse and Gold layers.

## Implemented Components

| Component | Purpose |
|---|---|
| customers | Current customer records |
| transactions | Current transaction records |
| dim_customer_history | SCD Type 2 customer history |
| account_balance_history | Historical account balance snapshots |
| change_events | INSERT and UPDATE audit events |
| pipeline_watermarks | Successful processing checkpoints |
| load_history | Incremental loading metadata |

## Record Change Detection

Implemented deterministic SHA-256 record hashing using canonical JSON serialization.

Incoming records are classified as:

- New records
- Modified records
- Unchanged records

Only new and modified customer and transaction records are written to current-state target tables.

## Incremental Simulation

Implemented a synthetic second batch containing:

- 10 new customers
- 20 modified customers
- 100 new transactions
- 30 modified transactions
- 25 modified account balances
- 10 late-arriving transactions included in the new transactions

The original source datasets and existing Silver, Warehouse and Gold tables remain unchanged.

## Slowly Changing Dimension Type 2

Implemented customer version management using:

- Surrogate history keys
- Version numbers
- Valid-from timestamps
- Valid-to timestamps
- Current record indicators
- Partial unique indexes
- Historical record preservation

Historical validity represents the time changes were observed by the pipeline.

## Historical Account Snapshots

Implemented account balance snapshots across distinct successful batches to support historical balance analysis.

## Change Data Capture Concepts

Implemented snapshot-based INSERT and UPDATE change tracking with record identifiers, old hashes, new hashes, batch lineage and late-arrival indicators.

## Watermark Management

Implemented successful batch checkpoints and transaction event-time high watermarks.

Watermarks are updated transactionally and are not used to discard older transaction records.

## Data Quality and Testing

Implemented 20 incremental validation rules and 35 automated test cases covering:

- Deterministic hashing
- Change detection
- Primary key uniqueness
- SCD Type 2 consistency
- Historical date ranges
- Financial consistency
- Change event reconciliation
- Watermark management
- Late-arriving transactions
- Historical account snapshots

## Fault Tolerance and Idempotency

Implemented transactional loading, advisory lock coordination, pre-commit validation, rollback on failure and unique batch identifiers to prevent duplicate batch processing.

## Current Limitations

- Incremental processing is demonstrated using one fixed Silver source snapshot.
- Simulated changes are isolated from the production-style full-refresh pipeline.
- Source snapshots are scanned completely for hash comparison.
- True source-side incremental extraction is not yet implemented.
- Transaction-log-based CDC is not implemented.
- DELETE event handling is deferred.
- Historical account snapshots are not reconstructed from a financial ledger.
- The incremental customer history is not yet connected to warehouse fact tables.
- Failed execution attempts are not persisted in a separate failure audit table.

## Next Steps

Integrate pipeline stages with Apache Airflow, including task dependencies, scheduling, retry policies, monitoring and incremental batch orchestration.