# Day 7 – Gold Layer, Data Marts and Business KPIs

## Objective

Implement a business-ready Gold layer on top of the BankFlow dimensional data warehouse to support banking analytics, business intelligence and executive reporting.

## Technologies Used

- PostgreSQL
- SQL
- Python
- SQLAlchemy
- Psycopg
- Pytest
- DBeaver

## Gold Layer Architecture

The Gold layer transforms validated dimensional warehouse data into aggregated business data marts and reusable reporting views.

Bronze CSV → Silver Parquet → PostgreSQL Silver → Dimensional Warehouse → Gold Data Marts → Business Intelligence

## Data Marts

| Data Mart | Purpose |
|---|---|
| mart_executive_kpis | Bank-wide financial and operational KPIs |
| mart_branch_performance | Branch-level banking performance and ranking |
| mart_customer_segmentation | Rule-based customer balance segmentation |
| mart_monthly_transactions | Transaction trends and month-over-month growth |
| mart_loan_portfolio | Loan portfolio and defaulted loan analysis |
| mart_account_portfolio | Savings, current account and fixed deposit analysis |
| mart_monthly_payments | Monthly realized payment performance |

## Business KPIs

- Total and active customers
- Total and active accounts
- Active account balances
- Successful transaction volume
- Net transaction flow
- Transaction success rate
- Total original loan principal
- Defaulted loan percentage
- Realized loan payments
- Payment success rate
- Month-over-month transaction growth

## Customer Segmentation

Implemented deterministic customer segmentation using active account balances.

| Segment | Definition |
|---|---|
| No Active Account | No active accounts |
| Low Balance | Below LKR 10,000 |
| Medium Balance | LKR 10,000 to below 100,000 |
| High Balance | LKR 100,000 to below 1,000,000 |
| Premium Balance | LKR 1,000,000 or above |

The segmentation thresholds are demonstration business rules and are not official banking classification standards.

## SQL Transformation Features

- Common Table Expressions
- Conditional aggregation using FILTER
- CASE expressions
- Window functions
- DENSE_RANK
- LAG
- Calendar-based monthly aggregation
- Financial reconciliation
- Division-by-zero handling
- Independent fact aggregation to prevent join fan-out

## Gold Loading Pipeline

Implemented automated SQL-based loading using Python and SQLAlchemy.

The loading process includes:

- Warehouse validation
- Source freshness verification
- Advisory lock-based coordination
- Transactional full-refresh loading
- Seven Gold data marts
- Pre-commit data quality validation
- Transaction rollback on failure
- Gold load history and source lineage

## Data Quality and Testing

Implemented 20 Gold validation rules and 29 automated integration test cases.

Validation covers:

- Source-to-target completeness
- Financial reconciliation
- Customer segmentation correctness
- KPI calculations
- Month-over-month growth
- Source data lineage
- Reporting consistency

## Reporting Integration

Created seven PostgreSQL reporting views designed for future Power BI integration.

## Current Limitations

- Gold marts use a full-refresh loading strategy.
- Historical Gold snapshots are not retained.
- Customer segmentation uses demonstration thresholds.
- Financial measures are based on synthetic banking data.
- Original loan principal does not represent outstanding loan exposure.
- Transaction volume does not represent revenue.
- Production reporting access controls are not yet implemented.
- Complete end-to-end failure-injection testing is deferred.

## Next Steps

Implement incremental data loading, watermark-based processing, change detection, CDC concepts and historical data management.