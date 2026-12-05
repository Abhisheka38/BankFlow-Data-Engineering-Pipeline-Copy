# Day 10 – Apache Spark and PySpark Processing

## Objective

Extend the BankFlow banking data engineering platform with Apache Spark to support partition-based processing, scalable data transformations, financial analytics and performance benchmarking.

## Technologies

- Apache Spark 4.0.1
- PySpark
- Python 3.13
- Java 17
- Pandas
- Apache Parquet
- Apache Airflow
- Pytest

## Architecture

Implemented an independent Spark processing pipeline alongside the existing Pandas-based ETL pipeline.

Synthetic Banking Data → Spark DataFrame → Data Cleaning → Data Quality Rules → Reference Validation → Silver Parquet → Gold Analytics → Validation

## Dataset Generation

Implemented a configurable synthetic transaction generator supporting different dataset sizes, including 100,000, 500,000 and 1,000,000 records.

The generator reuses existing synthetic BankFlow account and branch identifiers and writes records incrementally to reduce memory consumption.

## Spark Configuration

- Local execution mode using local[2]
- Initial driver memory allocation of 1 GB
- Eight shuffle partitions
- Adaptive query execution
- Snappy Parquet compression
- Explicit transaction schema
- Fixed-precision decimal financial data

## Data Transformations

- Identifier normalization
- Category standardization
- Mandatory field validation
- Financial amount validation
- Duplicate transaction detection
- Account and branch reference validation
- Rejected record quarantine
- Transaction date derivation
- Signed and realized amount calculation

## Analytical Data Marts

| Data mart | Grain |
|---|---|
| Monthly transaction summary | Month |
| Branch performance | Branch |
| Channel performance | Channel |
| Account transaction summary | Account |
| High-value transactions | Transaction |

## Performance Optimization

Implemented and explored:

- Broadcast joins
- DataFrame caching and persistence
- Partitioned Parquet storage
- Partition pruning
- Repartitioning and coalescing
- Spark SQL execution plans
- Adaptive query execution
- Native Spark SQL functions

## Benchmarking

Compared Pandas and PySpark using identical source datasets, filtering conditions and branch-level aggregations.

Financial results were compared using integer minor units to avoid floating-point discrepancies.

The benchmark records median execution times across repeated trials and separately measures Spark startup time.

Actual benchmark results are stored in docs/evidence/day10_benchmarks/.

Spark performance is evaluated using measured results rather than assuming that distributed-capable processing is always faster.

## Data Quality

Implemented 20 Spark validation checks covering record reconciliation, transaction uniqueness, financial calculations, partition correctness and Gold aggregation consistency.

## Airflow Integration

Implemented bankflow_spark_processing, a five-task Airflow DAG for synthetic data generation, Spark transformation and data quality validation.

The DAG uses the existing BankFlow execution pool and a separate Spark Python environment.

## Automated Testing

- 15 Spark automated tests
- 5 additional Airflow DAG tests

## Current Limitations

- Spark runs locally rather than on a distributed cluster.
- All datasets are synthetic.
- Spark output is maintained separately from the PostgreSQL warehouse.
- Spark processing currently uses full-refresh Parquet outputs.
- Publication across all output directories is not fully atomic.
- Benchmark results reflect local hardware and dataset characteristics.
- Incremental Spark processing and distributed storage are future improvements.

## Next Steps

Containerize BankFlow services and processing environments using Docker and Docker Compose.