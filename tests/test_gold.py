
import json

import pytest

from sqlalchemy import text

from src.database.connection import get_engine

from src.validation.validate_gold import CHECKS

from src.gold.load_gold import MARTS


@pytest.fixture(scope="module")
def engine():

    database_engine = get_engine()

    yield database_engine

    database_engine.dispose()


@pytest.mark.parametrize(

    "check_name, query",

    list(CHECKS.items()),

    ids=list(CHECKS.keys())

)
def test_gold_quality(engine, check_name, query):

    with engine.begin() as connection:

        connection.execute(text(
            "SELECT pg_advisory_xact_lock(42001)"
        ))

        result = connection.execute(
            text(query)
        ).scalar_one_or_none()

        assert result is True, (

            f"Gold quality check failed: {check_name}"

        )


def test_gold_tables_exist(engine):

    expected = set(MARTS) | {"load_history"}

    with engine.connect() as connection:

        rows = connection.execute(text("""

            SELECT tablename

            FROM pg_tables

            WHERE schemaname = 'gold'

        """)).fetchall()

        actual = {row[0] for row in rows}

        assert expected.issubset(actual)


def test_reporting_views_exist(engine):

    expected = {

        "vw_executive_kpis",

        "vw_branch_performance",

        "vw_customer_segmentation",

        "vw_monthly_transactions",

        "vw_loan_portfolio",

        "vw_account_portfolio",

        "vw_monthly_payments"

    }

    with engine.connect() as connection:

        rows = connection.execute(text("""

            SELECT viewname

            FROM pg_views

            WHERE schemaname = 'gold'

        """)).fetchall()

        actual = {row[0] for row in rows}

        assert expected.issubset(actual)


def test_gold_load_history(engine):

    with engine.begin() as connection:

        connection.execute(text(
            "SELECT pg_advisory_xact_lock(42001)"
        ))

        latest = connection.execute(text("""

            SELECT mart_counts, total_records

            FROM gold.load_history

            WHERE status = 'success'

            ORDER BY load_id DESC

            LIMIT 1

        """)).mappings().first()

        assert latest is not None

        expected = latest["mart_counts"]

        if isinstance(expected, str):

            expected = json.loads(expected)

        actual = {}

        for table in MARTS:

            actual[table] = connection.execute(

                text(
                    f"SELECT COUNT(*) "
                    f"FROM gold.{table}"
                )

            ).scalar_one()

        assert actual == expected

        assert sum(actual.values()) == (
            latest["total_records"]
        )


def test_customer_reporting_view(engine):

    with engine.connect() as connection:

        result = connection.execute(text("""

            SELECT

                (
                    SELECT COALESCE(
                        SUM(total_customers), 0
                    )

                    FROM gold.vw_customer_segmentation
                )

                =

                (
                    SELECT COUNT(*)

                    FROM gold.mart_customer_segmentation
                )

        """)).scalar_one()

        assert result is True


def test_monthly_payment_count(engine):

    with engine.connect() as connection:

        result = connection.execute(text("""

            SELECT

                (
                    SELECT COALESCE(
                        SUM(total_payments), 0
                    )

                    FROM gold.mart_monthly_payments
                )

                =

                (
                    SELECT COUNT(*)

                    FROM warehouse.fact_payments
                )

        """)).scalar_one()

        assert result is True


def test_account_portfolio_grain(engine):

    with engine.connect() as connection:

        result = connection.execute(text("""

            SELECT NOT EXISTS (

                SELECT branch_id, account_type

                FROM gold.mart_account_portfolio

                GROUP BY branch_id, account_type

                HAVING COUNT(*) > 1

            )

        """)).scalar_one()

        assert result is True


def test_loan_portfolio_grain(engine):

    with engine.connect() as connection:

        result = connection.execute(text("""

            SELECT NOT EXISTS (

                SELECT branch_id, loan_type

                FROM gold.mart_loan_portfolio

                GROUP BY branch_id, loan_type

                HAVING COUNT(*) > 1

            )

        """)).scalar_one()

        assert result is True


def test_branch_rank_correctness(engine):

    with engine.connect() as connection:

        result = connection.execute(text("""

            WITH expected AS (

                SELECT

                    branch_id,

                    DENSE_RANK() OVER (

                        ORDER BY active_account_balance DESC

                    ) AS expected_rank

                FROM gold.mart_branch_performance

            )

            SELECT NOT EXISTS (

                SELECT 1

                FROM gold.mart_branch_performance b

                JOIN expected e

                    ON b.branch_id = e.branch_id

                WHERE b.balance_rank <> e.expected_rank

            )

        """)).scalar_one()

        assert result is True


def test_gold_transaction_rollback(engine):

    with engine.begin() as connection:

        connection.execute(text(
            "SELECT pg_advisory_xact_lock(42001)"
        ))

        before = connection.execute(text("""

            SELECT COUNT(*)

            FROM gold.mart_executive_kpis

        """)).scalar_one()

        savepoint = connection.begin_nested()

        try:

            connection.execute(text("""

                DELETE FROM gold.mart_executive_kpis

            """))

            during = connection.execute(text("""

                SELECT COUNT(*)

                FROM gold.mart_executive_kpis

            """)).scalar_one()

            assert during == 0

        finally:

            savepoint.rollback()

        after = connection.execute(text("""

            SELECT COUNT(*)

            FROM gold.mart_executive_kpis

        """)).scalar_one()

        assert before == 1

        assert after == before
