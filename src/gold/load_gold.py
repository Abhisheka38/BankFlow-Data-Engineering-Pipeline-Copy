
import json

from pathlib import Path

from sqlalchemy import text

from src.database.connection import get_engine

from src.validation.validate_warehouse import (
    validate_warehouse
)

from src.validation.validate_gold import (
    run_gold_checks
)


BASE_DIR = Path(__file__).resolve().parents[2]

GOLD_SQL_DIR = BASE_DIR / "sql" / "gold"


LOAD_FILES = [

    "03_load_executive_kpis.sql",

    "04_load_branch_performance.sql",

    "05_load_customer_segmentation.sql",

    "06_load_monthly_transactions.sql",

    "07_load_loan_portfolio.sql",

    "08_load_account_portfolio.sql",

    "09_load_monthly_payments.sql"

]


MARTS = [

    "mart_executive_kpis",

    "mart_branch_performance",

    "mart_customer_segmentation",

    "mart_monthly_transactions",

    "mart_loan_portfolio",

    "mart_account_portfolio",

    "mart_monthly_payments"

]


def execute_sql_file(connection, filename):

    file_path = GOLD_SQL_DIR / filename

    if not file_path.exists():

        raise FileNotFoundError(
            f"SQL file not found: {file_path}"
        )

    sql_script = file_path.read_text(
        encoding="utf-8"
    )

    if not sql_script.strip():

        raise ValueError(
            f"SQL file is empty: {filename}"
        )

    connection.exec_driver_sql(sql_script)

    print(f"[EXECUTED] {filename}")


def get_latest_warehouse_load(connection):

    result = connection.execute(text("""

        SELECT

            load_id,

            source_silver_load_id,

            source_silver_batch,

            snapshot_date,

            dimension_counts,

            fact_counts

        FROM warehouse.load_history

        WHERE status = 'success'

        ORDER BY load_id DESC

        LIMIT 1

    """)).mappings().first()

    if result is None:

        raise RuntimeError(
            "No successful warehouse load found."
        )

    return result


def verify_source_lineage(connection, warehouse_load):

    latest_silver_id = connection.execute(text("""

        SELECT MAX(load_id)

        FROM silver.load_history

        WHERE status = 'success'

    """)).scalar_one()

    if (
        warehouse_load["source_silver_load_id"]
        != latest_silver_id
    ):

        raise RuntimeError(

            "Warehouse data is outdated. "
            "Reload the warehouse before Gold."

        )


def verify_warehouse_counts(connection, warehouse_load):

    expected_counts = warehouse_load["fact_counts"]

    if isinstance(expected_counts, str):

        expected_counts = json.loads(expected_counts)

    expected_tables = {

        "fact_transactions",

        "fact_payments",

        "fact_account_snapshot",

        "fact_loan_snapshot"

    }

    if set(expected_counts) != expected_tables:

        raise RuntimeError(
            "Unexpected warehouse fact metadata."
        )

    for table, expected in expected_counts.items():

        actual = connection.execute(

            text(
                f"SELECT COUNT(*) "
                f"FROM warehouse.{table}"
            )

        ).scalar_one()

        if actual != expected:

            raise RuntimeError(

                f"Warehouse count mismatch: {table}. "

                f"Expected {expected}, got {actual}"

            )


def clear_gold_marts(connection):

    table_names = ", ".join(

        f"gold.{table}"

        for table in MARTS

    )

    connection.exec_driver_sql(

        f"TRUNCATE TABLE {table_names}"

    )

    print("[SUCCESS] Cleared existing Gold marts")


def get_mart_counts(connection):

    counts = {}

    for table in MARTS:

        count = connection.execute(

            text(
                f"SELECT COUNT(*) "
                f"FROM gold.{table}"
            )

        ).scalar_one()

        counts[table] = count

        print(f"[LOADED] {table}: {count} records")

    return counts


def load_gold():

    print("\nValidating warehouse...\n")

    validate_warehouse()

    engine = get_engine()

    print("\nStarting Gold layer loading...\n")

    try:

        with engine.begin() as connection:

            connection.execute(text(
                "SELECT pg_advisory_xact_lock(42001)"
            ))

            warehouse_load = (
                get_latest_warehouse_load(connection)
            )

            verify_source_lineage(
                connection,
                warehouse_load
            )

            verify_warehouse_counts(
                connection,
                warehouse_load
            )

            print(

                "Source warehouse load ID:",

                warehouse_load["load_id"]

            )

            print(

                "Source Silver batch:",

                warehouse_load["source_silver_batch"]

            )

            print(

                "Snapshot date:",

                warehouse_load["snapshot_date"]

            )

            clear_gold_marts(connection)

            for filename in LOAD_FILES:

                execute_sql_file(
                    connection,
                    filename
                )

            mart_counts = get_mart_counts(
                connection
            )

            total_records = sum(
                mart_counts.values()
            )

            connection.execute(

                text("""

                    INSERT INTO gold.load_history (

                        source_warehouse_load_id,

                        source_silver_load_id,

                        source_silver_batch,

                        snapshot_date,

                        mart_counts,

                        total_records,

                        status

                    )

                    VALUES (

                        :warehouse_load_id,

                        :silver_load_id,

                        :silver_batch,

                        :snapshot_date,

                        CAST(:mart_counts AS JSONB),

                        :total_records,

                        'success'

                    )

                """),

                {

                    "warehouse_load_id":
                        warehouse_load["load_id"],

                    "silver_load_id":
                        warehouse_load[
                            "source_silver_load_id"
                        ],

                    "silver_batch":
                        warehouse_load[
                            "source_silver_batch"
                        ],

                    "snapshot_date":
                        warehouse_load["snapshot_date"],

                    "mart_counts":
                        json.dumps(mart_counts),

                    "total_records":
                        total_records

                }

            )

            # Validate before committing the transaction.

            run_gold_checks(connection)

        print("\n--- Gold Loading Summary ---")

        print(
            "Total marts loaded:",
            len(mart_counts)
        )

        print(
            "Total Gold records:",
            total_records
        )

        print(
            "\nGold layer loading committed successfully!"
        )

    except Exception:

        print(

            "\nGold loading failed. "

            "Uncommitted changes were rolled back."

        )

        raise

    finally:

        engine.dispose()


if __name__ == "__main__":

    load_gold()
