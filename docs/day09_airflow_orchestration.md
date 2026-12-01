# Day 9 – Apache Airflow and Pipeline Orchestration

## Objective

Automate the BankFlow banking data engineering pipeline using Apache Airflow, enabling dependency management, scheduling, execution monitoring, task retries and data quality enforcement.

## Technologies

- Apache Airflow 3.4.0
- Python 3.13
- PostgreSQL
- SQLite metadata database
- Bash
- Pytest
- Pandas
- SQLAlchemy

## Architecture

Implemented a separate Airflow orchestration environment while preserving the existing BankFlow processing environment.

Airflow coordinates the execution of existing ingestion, transformation, validation and loading scripts.

## Implemented DAGs

| DAG | Purpose | Tasks |
|---|---|---:|
| bankflow_daily_etl | End-to-end banking ETL pipeline | 19 |
| bankflow_incremental_validation | Incremental data quality verification | 5 |
| bankflow_retry_demo | Temporary failure and recovery demonstration | 2 |

## Main ETL Workflow

Source Data Generation → Bronze Ingestion → Bronze Validation → Profiling → Silver Transformation → Silver Validation → PostgreSQL Loading → Analytics and Warehouse Processing → Gold Transformation → Final Validation

## Airflow Features

- BashOperator-based ETL execution
- PythonOperator-based environment verification
- EmptyOperator-based workflow organization
- DAG dependency management
- Manual triggering and cron scheduling
- Task retries and exponential backoff
- Execution timeouts
- Active run limits
- Airflow Variables
- Connection configuration
- XCom metadata demonstration
- Shared execution pools
- Task-level monitoring and logs

## Data Quality Gates

Validation tasks are positioned between pipeline stages to prevent invalid data from being passed to downstream transformations.

## Fault Tolerance

Implemented retry policies and a separate temporary failure demonstration DAG to verify automatic task recovery.

Existing database transactions provide rollback protection when loading fails.

## Resource Management

Configured a lightweight local development deployment with limited task concurrency and a shared execution pool.

Airflow and BankFlow dependencies are maintained in separate virtual environments.

## Automated Testing

Implemented 20 DAG configuration tests covering:

- DAG discovery
- Import error detection
- Task counts
- Dependency correctness
- Retry configuration
- Data quality gates
- Pipeline command availability
- Execution pool configuration

## Current Limitations

- Local development deployment, not production infrastructure.
- Metadata is stored in a local SQLite database.
- Main pipeline loading remains primarily full-refresh.
- Source data generation is synthetic.
- Batch selection relies on the existing latest-batch implementation.
- Incremental validation is orchestrated separately from the main ETL workflow.
- Comprehensive cross-DAG locking and loader idempotency remain future improvements.
- External alerting and distributed execution are not yet implemented.

## Next Steps

Introduce Apache Spark and PySpark for scalable distributed data processing and compare processing performance against the existing Pandas implementation.