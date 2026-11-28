
from sqlalchemy import text

from src.database.connection import get_engine


CHECKS = {

    "Executive KPI grain": """
        SELECT COUNT(*) = 1
        FROM gold.mart_executive_kpis
    """,

    "Branch mart completeness": """
        SELECT NOT EXISTS (
            SELECT branch_id FROM silver.branches
            EXCEPT
            SELECT branch_id
            FROM gold.mart_branch_performance
        )
        AND
        (SELECT COUNT(*) FROM silver.branches)
        =
        (SELECT COUNT(*)
         FROM gold.mart_branch_performance)
    """,

    "Customer mart completeness": """
        SELECT NOT EXISTS (
            SELECT customer_id FROM silver.customers
            EXCEPT
            SELECT customer_id
            FROM gold.mart_customer_segmentation
        )
        AND
        (SELECT COUNT(*) FROM silver.customers)
        =
        (SELECT COUNT(*)
         FROM gold.mart_customer_segmentation)
    """,

    "Executive customer count": """
        SELECT total_customers =
            (SELECT COUNT(*) FROM silver.customers)
        FROM gold.mart_executive_kpis
    """,

    "Executive account count": """
        SELECT total_accounts =
            (SELECT COUNT(*)
             FROM warehouse.fact_account_snapshot)
        FROM gold.mart_executive_kpis
    """,

    "Executive loan count": """
        SELECT total_loans =
            (SELECT COUNT(*)
             FROM warehouse.fact_loan_snapshot)
        FROM gold.mart_executive_kpis
    """,

    "Executive transaction count": """
        SELECT total_transactions =
            (SELECT COUNT(*)
             FROM warehouse.fact_transactions)
        FROM gold.mart_executive_kpis
    """,

    "Executive payment count": """
        SELECT total_payments =
            (SELECT COUNT(*)
             FROM warehouse.fact_payments)
        FROM gold.mart_executive_kpis
    """,

    "Account balance reconciliation": """
        SELECT

            e.total_active_balance =

            (
                SELECT COALESCE(
                    SUM(f.current_balance), 0
                )
                FROM warehouse.fact_account_snapshot f
                JOIN warehouse.dim_account a
                    ON f.account_key = a.account_key
                WHERE a.account_status = 'Active'
            )

            AND

            e.total_active_balance =

            (
                SELECT COALESCE(
                    SUM(active_account_balance), 0
                )
                FROM gold.mart_account_portfolio
            )

        FROM gold.mart_executive_kpis e
    """,

    "Branch balance reconciliation": """
        SELECT total_active_balance =

            (SELECT COALESCE(
                SUM(active_account_balance), 0)
             FROM gold.mart_branch_performance)

        FROM gold.mart_executive_kpis
    """,

    "Customer balance reconciliation": """
        SELECT total_active_balance =

            (SELECT COALESCE(
                SUM(active_account_balance), 0)
             FROM gold.mart_customer_segmentation)

        FROM gold.mart_executive_kpis
    """,

    "Transaction volume reconciliation": """
        SELECT transaction_volume =

            (SELECT COALESCE(SUM(amount), 0)
             FROM warehouse.fact_transactions
             WHERE transaction_status = 'Successful')

        AND transaction_volume =

            (SELECT COALESCE(SUM(transaction_volume), 0)
             FROM gold.mart_monthly_transactions)

        AND transaction_volume =

            (SELECT COALESCE(SUM(transaction_volume), 0)
             FROM gold.mart_branch_performance)

        FROM gold.mart_executive_kpis
    """,

    "Net transaction flow reconciliation": """
        SELECT net_transaction_flow =

            (SELECT COALESCE(SUM(realized_amount), 0)
             FROM warehouse.fact_transactions)

        AND net_transaction_flow =

            (SELECT COALESCE(SUM(net_transaction_flow), 0)
             FROM gold.mart_monthly_transactions)

        FROM gold.mart_executive_kpis
    """,

    "Loan principal reconciliation": """
        SELECT total_loan_principal =

            (SELECT COALESCE(SUM(principal_amount), 0)
             FROM warehouse.fact_loan_snapshot)

        AND total_loan_principal =

            (SELECT COALESCE(SUM(total_loan_principal), 0)
             FROM gold.mart_loan_portfolio)

        FROM gold.mart_executive_kpis
    """,

    "Payment reconciliation": """
        SELECT total_realized_payments =

            (SELECT COALESCE(
                SUM(realized_payment_amount), 0)
             FROM warehouse.fact_payments)

        AND total_realized_payments =

            (SELECT COALESCE(
                SUM(total_realized_payments), 0)
             FROM gold.mart_monthly_payments)

        AND total_realized_payments =

            (SELECT COALESCE(
                SUM(total_realized_payments), 0)
             FROM gold.mart_loan_portfolio)

        FROM gold.mart_executive_kpis
    """,

    "Customer segment correctness": """
        SELECT NOT EXISTS (

            SELECT 1

            FROM gold.mart_customer_segmentation

            WHERE customer_segment IS DISTINCT FROM

                CASE

                    WHEN active_accounts = 0
                        THEN 'No Active Account'

                    WHEN active_account_balance < 10000
                        THEN 'Low Balance'

                    WHEN active_account_balance < 100000
                        THEN 'Medium Balance'

                    WHEN active_account_balance < 1000000
                        THEN 'High Balance'

                    ELSE 'Premium Balance'

                END

        )
    """,

    "Monthly transaction count reconciliation": """
        SELECT total_transactions =

            (SELECT COALESCE(SUM(total_transactions), 0)
             FROM gold.mart_monthly_transactions)

        FROM gold.mart_executive_kpis
    """,

    "Executive KPI rate correctness": """
        SELECT

            transaction_success_rate IS NOT DISTINCT FROM

                ROUND(
                    100.0 * successful_transactions
                    / NULLIF(total_transactions, 0), 2
                )

            AND

            defaulted_loan_percentage IS NOT DISTINCT FROM

                ROUND(
                    100.0 * defaulted_loans
                    / NULLIF(total_loans, 0), 2
                )

            AND

            payment_success_rate IS NOT DISTINCT FROM

                ROUND(
                    100.0 * successful_payments
                    / NULLIF(total_payments, 0), 2
                )

        FROM gold.mart_executive_kpis
    """,

    "Month over month growth correctness": """
        WITH expected AS (

            SELECT

                month_start,

                transaction_volume,

                LAG(transaction_volume) OVER (
                    ORDER BY month_start
                ) AS previous_volume

            FROM gold.mart_monthly_transactions

        )

        SELECT NOT EXISTS (

            SELECT 1

            FROM gold.mart_monthly_transactions m

            JOIN expected e
                ON m.month_start = e.month_start

            WHERE

                m.previous_month_volume
                    IS DISTINCT FROM e.previous_volume

                OR

                m.month_over_month_growth_pct
                    IS DISTINCT FROM

                    ROUND(

                        100.0 *
                        (e.transaction_volume - e.previous_volume)
                        / NULLIF(e.previous_volume, 0),

                        2

                    )

        )
    """,

    "Gold data lineage": """
        SELECT COALESCE(

            (
                SELECT

                    g.source_warehouse_load_id = w.load_id

                    AND

                    g.source_silver_load_id =
                        w.source_silver_load_id

                    AND

                    g.source_silver_batch =
                        w.source_silver_batch

                    AND

                    g.snapshot_date = w.snapshot_date

                    AND

                    g.source_silver_load_id = (
                        SELECT MAX(load_id)
                        FROM silver.load_history
                        WHERE status = 'success'
                    )

                FROM gold.load_history g

                CROSS JOIN (

                    SELECT *
                    FROM warehouse.load_history
                    WHERE status = 'success'
                    ORDER BY load_id DESC
                    LIMIT 1

                ) w

                ORDER BY g.load_id DESC

                LIMIT 1
            ),

            FALSE

        )
    """

}


def run_gold_checks(connection):

    passed = 0

    failed = 0

    print("\nStarting Gold layer validation...\n")

    for name, query in CHECKS.items():

        result = connection.execute(
            text(query)
        ).scalar_one_or_none()

        if result is True:

            print(f"[PASS] {name}")

            passed += 1

        else:

            print(f"[FAIL] {name}")

            failed += 1

    print("\n--- Gold Validation Summary ---")

    print(f"Total checks: {len(CHECKS)}")

    print(f"Passed: {passed}")

    print(f"Failed: {failed}")

    if failed:

        raise RuntimeError(
            f"{failed} Gold validation checks failed."
        )

    print("\nGold layer validation successful!")


def validate_gold():

    engine = get_engine()

    try:

        with engine.begin() as connection:

            connection.execute(text(
                "SELECT pg_advisory_xact_lock(42001)"
            ))

            run_gold_checks(connection)

    finally:

        engine.dispose()


if __name__ == "__main__":

    validate_gold()
