# BankFlow-Data-Engineering-Pipeline-Copy
End-to-end banking data engineering pipeline using Python, Pandas, PostgreSQL, Apache Airflow, PySpark and Docker.

## Project Progress

### Day 01 – Project Setup

- GitHub repository initialization
- Python virtual environment configuration
- Project directory structure
- Dependency management
- Environment configuration

### Day 02 – Data Generation and Bronze Ingestion

- Generated six synthetic banking datasets containing 15,720 records.
- Implemented a Python-based batch ingestion pipeline.
- Implemented timestamp-based Bronze storage.
- Added source schema validation and ingestion metadata.
- Implemented SHA-256 file integrity verification.
- Implemented primary key, foreign key and financial business rule validation.
- Added failure handling for incomplete ingestion batches.

### Pipeline Architecture

Source CSV Files → Batch Ingestion → Bronze Layer → Data Quality Validation → Silver Layer (planned) → Gold Layer (planned)

### Technologies

Python, Pandas, JSON, CSV, SHA-256, Git and GitHub.

### Data Privacy

All banking data used in this project is synthetically generated. The project does not use real customer records or confidential banking information.

### Day 03 – Data Cleaning and Silver Transformations

- Implemented automated Bronze data profiling.
- Developed reusable data cleaning and standardization functions.
- Implemented banking-specific data transformations.
- Added customer segmentation and account balance categorization.
- Implemented signed and realized transaction amount calculations.
- Added loan maturity date and payment transformations.
- Converted cleaned CSV datasets into Apache Parquet format.
- Implemented invalid record quarantine and record reconciliation.
- Added Silver layer metadata and data lineage tracking.
- Implemented Silver data quality validation.
- Developed automated unit tests using Pytest.

**Technologies:** Python, Pandas, NumPy, PyArrow, Apache Parquet, JSON and Pytest.

**Architecture:**

Source Data → Bronze Ingestion → Data Profiling → Silver Transformations → Silver Validation → Gold Analytics (Planned)

### Day 04 – PostgreSQL Database Integration

- Configured a local PostgreSQL database for banking data storage.
- Designed a relational database schema containing six banking entities.
- Implemented primary keys, foreign keys and database constraints.
- Created indexes for commonly queried columns.
- Implemented secure database configuration using environment variables.
- Developed Python database connectivity using SQLAlchemy and Psycopg.
- Implemented automated Silver Parquet-to-PostgreSQL loading.
- Added transactional full-refresh processing and rollback handling.
- Implemented exact decimal storage for financial amounts.
- Added database-level data lineage and load history tracking.
- Implemented automated database validation and integration testing.

**Technologies:** PostgreSQL, SQL, Python, Pandas, SQLAlchemy, Psycopg, PyArrow, DBeaver and Pytest.

**Pipeline Architecture:**

Source CSV → Bronze Ingestion → Silver Transformation → PostgreSQL Loading → Database Validation → Gold Analytics (Planned)

## Day 5 – Advanced SQL & Analytical Processing

Implemented a PostgreSQL analytical processing layer on top of validated Silver banking datasets.

### Features

- Advanced SQL joins, CTEs, and correlated subqueries
- Window functions and time-series analysis
- Customer 360 analytical dataset
- Branch performance analysis
- Daily transaction aggregation
- Loan and account portfolio analysis
- Reusable analytical views
- Materialized views and stored procedures
- Automated materialized view refresh
- Partial and composite indexes
- SQL query execution plan analysis
- Analytical data quality validation
- Parameterized integration testing

### Analytics Architecture

Silver Parquet → PostgreSQL Silver Schema → Analytical Views → Materialized Views → Future Gold Layer

### Analytical Database Objects

- 5 analytical views
- 2 materialized views
- 1 refresh stored procedure
- 15 analytical validation rules
- 18 analytics integration test cases

### Running the Analytics Layer

```bash
python -m src.database.init_analytics
python -m src.database.refresh_analytics
python -m src.validation.validate_analytics
python -m pytest tests/test_analytics.py -v
```

Detailed implementation documentation: [Day 5 – Advanced SQL](docs/day05_advanced_sql.md)

### Analytics Implementation Screenshots

#### PostgreSQL Database Structure
![Database Structure](docs/evidence/day05_database_structure.png)

#### Customer 360 Analysis
![Customer 360](docs/evidence/day05_customer_360.png)

#### Branch Performance Analysis
![Branch Performance](docs/evidence/day05_branch_performance.png)

#### SQL Query Optimization
![Execution Plan](docs/evidence/day05_execution_plan.png)

## Day 6 – Data Warehousing & Dimensional Modelling

Implemented a dimensional banking data warehouse using PostgreSQL, SQL, Python and SQLAlchemy.

### Warehouse Features

- Star schema and fact constellation architecture
- Fact and dimension tables
- Surrogate and natural keys
- Automatically generated date dimension
- Conformed dimensions
- SCD Type 1 dimension management
- SQL-based ELT transformations
- Transactional fact loading
- Financial reconciliation
- Data lineage and warehouse load history
- Automated warehouse validation and testing

### Warehouse Components

| Component | Count |
|---|---:|
| Dimension tables | 5 |
| Fact tables | 4 |
| Load history tables | 1 |
| Warehouse validation rules | 20 |
| Warehouse integration tests | 27 |

### Running the Warehouse Pipeline

```bash
python -m src.warehouse.init_warehouse
python -m src.warehouse.load_warehouse
python -m src.validation.validate_warehouse
python -m pytest tests/test_warehouse.py -v
```

### Warehouse Architecture

Bronze CSV → Silver Parquet → PostgreSQL Silver → Dimensional Warehouse → Gold Layer

### Data Warehouse Evidence

![Warehouse Structure](docs/evidence/day06_warehouse_structure.png)

![Star Schema](docs/evidence/day06_star_schema.png)

![Warehouse Validation](docs/evidence/day06_validation.png)

Detailed documentation: [Day 6 – Data Warehousing](docs/day06_data_warehouse.md)

## Day 7 – Gold Layer & Business Analytics

Implemented a business-ready Gold layer using PostgreSQL, SQL and Python to support banking analytics and future Power BI reporting.

### Gold Layer Features

- Seven business-oriented data marts
- Executive banking KPIs
- Branch performance ranking
- Rule-based customer segmentation
- Monthly transaction trend analysis
- Month-over-month growth calculations
- Loan portfolio analytics
- Fixed deposit and account portfolio analytics
- Monthly payment monitoring
- Power BI-ready reporting views
- Transactional Gold loading
- Pre-commit financial reconciliation
- Warehouse-to-Gold data lineage
- Automated data quality testing

### Gold Components

| Component | Count |
|---|---:|
| Business data marts | 7 |
| Reporting views | 7 |
| Load history tables | 1 |
| Gold validation rules | 20 |
| Gold integration tests | 29 |

### Running the Gold Pipeline

```bash
python -m src.gold.init_gold
python -m src.gold.load_gold
python -m src.validation.validate_gold
python -m pytest tests/test_gold.py -v
```

### Gold Layer Evidence

#### Database Structure

![Gold Database Structure](docs/evidence/day07_gold_structure.png)

#### Executive Banking KPIs

![Executive KPIs](docs/evidence/day07_executive_kpis.png)

#### Customer Segmentation

![Customer Segmentation](docs/evidence/day07_customer_segmentation.png)

#### Monthly Transaction Analytics

![Monthly Transactions](docs/evidence/day07_monthly_transactions.png)

#### Gold Layer Validation

![Gold Validation](docs/evidence/day07_gold_validation.png)

Detailed documentation: [Day 7 – Gold Layer](docs/day07_gold_layer.md)

## Day 8 – Incremental Data Loading and CDC

Implemented an isolated incremental processing module using Python and PostgreSQL to demonstrate efficient change-based data loading and historical banking data management.

### Incremental Processing Features

- SHA-256 record hashing
- New and modified record detection
- PostgreSQL UPSERT
- Unchanged record skipping
- Batch-based processing checkpoints
- Event-time watermark monitoring
- SCD Type 2 customer history
- Historical account balance snapshots
- Snapshot-based CDC event tracking
- Late-arriving transaction handling
- Transactional loading and rollback
- Idempotent batch processing
- Automated data quality validation

### Incremental Components

| Component | Count |
|---|---:|
| Incremental database tables | 7 |
| Analytical views | 4 |
| Validation rules | 20 |
| Automated tests | 35 |

### Running the Incremental Pipeline

```bash
python -m src.incremental.init_incremental

python -m src.incremental.load_incremental

python -m src.incremental.load_incremental --simulate

python -m src.validation.validate_incremental

python -m pytest tests/test_incremental.py -v
```

The baseline and simulation commands use one fixed Silver source snapshot. Replaying an already processed batch does not create duplicate records.

### Incremental Processing Evidence

#### Database Structure

![Incremental Database Structure](docs/evidence/day08_database_structure.png)

#### Incremental Loading

![Incremental Loading](docs/evidence/day08_incremental_loading.png)

#### SCD Type 2 Customer History

![SCD Type 2](docs/evidence/day08_scd_type2.png)

#### Change Data Capture Events

![CDC Events](docs/evidence/day08_cdc_events.png)

#### Processing Watermarks

![Watermarks](docs/evidence/day08_watermarks.png)

#### Incremental Validation

![Incremental Validation](docs/evidence/day08_validation.png)

Detailed documentation: [Day 8 – Incremental Loading](docs/day08_incremental_loading.md)

## Day 9 – Apache Airflow Orchestration

Implemented Apache Airflow to automate, schedule and monitor the BankFlow end-to-end banking data engineering pipeline.

### Orchestration Features

- Automated Bronze, Silver, Warehouse and Gold processing
- DAG-based task dependency management
- Data quality validation gates
- BashOperator and PythonOperator integration
- Retry policies and exponential backoff
- Cron-based scheduling
- Task execution timeouts
- Shared resource pools
- Airflow Variables and Connections
- XCom metadata handling
- Execution monitoring and task logs
- Automated DAG testing

### Implemented DAGs

| DAG | Tasks |
|---|---:|
| Main Banking ETL | 19 |
| Incremental Validation | 5 |
| Retry Demonstration | 2 |
| Total | 26 |

### Installation

```bash
bash orchestration/scripts/setup_airflow.sh
```

### Start Airflow

```bash
bash orchestration/scripts/start_airflow.sh
```

Open the Airflow web interface at http://localhost:8080.

### Configure Airflow

```bash
source orchestration/scripts/airflow_env.sh

airflow variables set bankflow_environment development

airflow pools set bankflow_pipeline 1 "BankFlow execution pool"
```

### Run DAG Tests

```bash
python -m pytest orchestration/tests/ -v
```

### Airflow Orchestration Evidence

#### Pipeline DAGs

![BankFlow DAGs](docs/evidence/day09_dag_list.png)

#### ETL Workflow

![ETL DAG](docs/evidence/day09_etl_graph.png)

#### Successful Pipeline Execution

![ETL Success](docs/evidence/day09_etl_success.png)

#### Incremental Validation

![Incremental Validation](docs/evidence/day09_incremental_dag.png)

#### Automatic Retry Recovery

![Retry Success](docs/evidence/day09_retry_success.png)

#### Automated DAG Testing

![DAG Tests](docs/evidence/day09_dag_tests.png)

Detailed documentation: [Day 9 – Apache Airflow Orchestration](docs/day09_airflow_orchestration.md)

## Day 10 – Apache Spark and PySpark

Extended BankFlow with a Spark-based data processing pipeline to support larger synthetic banking transaction datasets and partition-based analytical processing.

### Spark Processing Features

- Configurable large-scale synthetic transaction generation
- Explicit Spark DataFrame schemas
- Fixed-precision financial data processing
- Data cleaning and business rule validation
- Broadcast joins and reference validation
- Rejected record quarantine
- Spark SQL and window functions
- Partitioned Parquet storage
- Adaptive query execution
- DataFrame caching and persistence
- Pandas vs PySpark performance benchmarking
- Airflow-based Spark orchestration

### Spark Data Marts

| Data Mart | Description |
|---|---|
| Monthly Transaction Summary | Monthly credits, debits and net flow |
| Branch Performance | Transaction volume and branch ranking |
| Channel Performance | Channel-level transaction success metrics |
| Account Transaction Summary | Account-level transaction analytics |
| High-Value Transactions | Successful transactions above an illustrative threshold |

### Installation

```bash
bash spark/scripts/setup_spark.sh
source spark/scripts/spark_env.sh
```

### Generate Data

```bash
python -m src.spark.generate_large_data --rows 100000
```

### Execute Spark Pipeline

```bash
python -m src.spark.run_spark_pipeline
python -m src.validation.validate_spark
```

### Performance Benchmark

```bash
python -m src.spark.benchmark --repeats 3
```

### Automated Testing

```bash
python -m pytest spark/tests/ -v
```

### Airflow Integration

DAG ID: bankflow_spark_processing

Generate Large Dataset → Spark Processing → Data Quality Validation

### Implementation Evidence

#### Spark Processing

![Spark Pipeline](docs/evidence/day10_spark_pipeline.png)

#### Data Quality Validation

![Spark Validation](docs/evidence/day10_spark_validation.png)

#### Performance Benchmarking

![Benchmark](docs/evidence/day10_benchmark.png)

#### Automated Testing

![Spark Tests](docs/evidence/day10_spark_tests.png)

#### Airflow Spark DAG

![Spark DAG](docs/evidence/day10_spark_dag_success.png)

Detailed documentation: [Day 10 – Apache Spark Processing](docs/day10_spark_processing.md)