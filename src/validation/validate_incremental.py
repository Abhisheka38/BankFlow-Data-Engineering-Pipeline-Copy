
from sqlalchemy import text

from src.database.connection import get_engine


CHECKS = {

    "Successful load exists": """

        SELECT EXISTS (

            SELECT 1

            FROM incremental.load_history

            WHERE status = 'success'

        )

    """,

    "Customer primary key uniqueness": """

        SELECT COUNT(*) =
            COUNT(DISTINCT customer_id)

        FROM incremental.customers

    """,

    "Transaction primary key uniqueness": """

        SELECT COUNT(*) =
            COUNT(DISTINCT transaction_id)

        FROM incremental.transactions

    """,

    "One current customer version": """

        SELECT NOT EXISTS (

            SELECT customer_id

            FROM incremental.dim_customer_history

            GROUP BY customer_id

            HAVING COUNT(*) FILTER (

                WHERE is_current = TRUE

            ) <> 1

        )

    """,

    "Customer history completeness": """

        SELECT NOT EXISTS (

            SELECT customer_id

            FROM incremental.customers

            EXCEPT

            SELECT customer_id

            FROM incremental.dim_customer_history

            WHERE is_current = TRUE

        )

        AND NOT EXISTS (

            SELECT customer_id

            FROM incremental.dim_customer_history

            WHERE is_current = TRUE

            EXCEPT

            SELECT customer_id

            FROM incremental.customers

        )

    """,

    "Current customer hash consistency": """

        SELECT NOT EXISTS (

            SELECT 1

            FROM incremental.customers c

            JOIN incremental.dim_customer_history h

                ON c.customer_id = h.customer_id

                AND h.is_current = TRUE

            WHERE c.record_hash <> h.record_hash

                OR c.payload <> h.payload

        )

    """,

    "Valid historical date ranges": """

        SELECT NOT EXISTS (

            SELECT 1

            FROM incremental.dim_customer_history

            WHERE valid_to IS NOT NULL

            AND valid_to <= valid_from

        )

    """,

    "No overlapping customer versions": """

        SELECT NOT EXISTS (

            SELECT 1

            FROM incremental.dim_customer_history a

            JOIN incremental.dim_customer_history b

                ON a.customer_id = b.customer_id

                AND a.customer_history_key
                    < b.customer_history_key

            WHERE

                tstzrange(

                    a.valid_from,

                    a.valid_to,

                    '[)'

                )

                &&

                tstzrange(

                    b.valid_from,

                    b.valid_to,

                    '[)'

                )

        )

    """,

    "Customer version sequence": """

        SELECT NOT EXISTS (

            SELECT customer_id

            FROM incremental.dim_customer_history

            GROUP BY customer_id

            HAVING MIN(version_number) <> 1

            OR MAX(version_number) <> COUNT(*)

        )

    """,

    "Valid account balances": """

        SELECT NOT EXISTS (

            SELECT 1

            FROM incremental.account_balance_history

            WHERE current_balance < 0

        )

    """,

    "Valid transaction amounts": """

        SELECT NOT EXISTS (

            SELECT 1

            FROM incremental.transactions

            WHERE COALESCE(

                (payload ->> 'amount')::NUMERIC,

                0

            ) <= 0

        )

    """,

    "Transaction realized amount consistency": """

        SELECT NOT EXISTS (

            SELECT 1

            FROM incremental.transactions

            WHERE

                (payload ->> 'realized_amount')::NUMERIC

                IS DISTINCT FROM

                CASE

                    WHEN payload ->> 'transaction_status'
                        = 'Successful'

                    THEN

                        CASE

                            WHEN payload
                                ->> 'transaction_type'
                                = 'Credit'

                            THEN

                                (payload ->> 'amount')
                                    ::NUMERIC

                            ELSE

                                -(payload ->> 'amount')
                                    ::NUMERIC

                        END

                    ELSE 0

                END

        )

    """,

    "Watermark completeness": """

        SELECT COUNT(*) = 3

        FROM incremental.pipeline_watermarks

        WHERE dataset_name IN (

            'customers',

            'transactions',

            'accounts'

        )

    """,

    "Watermarks reference successful loads": """

        SELECT NOT EXISTS (

            SELECT 1

            FROM incremental.pipeline_watermarks w

            JOIN incremental.load_history h

                ON w.last_successful_load_id
                    = h.load_id

            WHERE h.status <> 'success'

                OR w.last_batch_id <> h.batch_id

                OR w.last_source_silver_load_id
                    <> h.source_silver_load_id

        )

    """,

    "Transaction event watermark consistency": """

        SELECT

            last_event_timestamp >= (

                SELECT MAX(transaction_timestamp)

                FROM incremental.transactions

            )

        FROM incremental.pipeline_watermarks

        WHERE dataset_name = 'transactions'

    """,

    "Change event reconciliation": """

        SELECT NOT EXISTS (

            SELECT 1

            FROM incremental.load_history h

            CROSS JOIN (

                VALUES ('customers'), ('transactions')

            ) AS d(dataset)

            WHERE h.status = 'success'

            AND (

                COALESCE(

                    (h.metrics -> d.dataset
                        ->> 'inserted')::BIGINT,

                    -1

                ) <>

                (

                    SELECT COUNT(*)

                    FROM incremental.change_events e

                    WHERE e.load_id = h.load_id

                    AND e.dataset_name = d.dataset

                    AND e.operation = 'INSERT'

                )

                OR

                COALESCE(

                    (h.metrics -> d.dataset
                        ->> 'updated')::BIGINT,

                    -1

                ) <>

                (

                    SELECT COUNT(*)

                    FROM incremental.change_events e

                    WHERE e.load_id = h.load_id

                    AND e.dataset_name = d.dataset

                    AND e.operation = 'UPDATE'

                )

            )

        )

    """,

    "Input change count reconciliation": """

        SELECT NOT EXISTS (

            SELECT 1

            FROM incremental.load_history h

            CROSS JOIN (

                VALUES ('customers'), ('transactions')

            ) AS d(dataset)

            WHERE h.status = 'success'

            AND

                (h.metrics -> d.dataset
                    ->> 'input_rows')::BIGINT

                IS DISTINCT FROM

                (

                    (h.metrics -> d.dataset
                        ->> 'inserted')::BIGINT

                    +

                    (h.metrics -> d.dataset
                        ->> 'updated')::BIGINT

                    +

                    (h.metrics -> d.dataset
                        ->> 'unchanged')::BIGINT

                )

        )

    """,

    "Account snapshot count reconciliation": """

        SELECT NOT EXISTS (

            SELECT 1

            FROM incremental.load_history h

            WHERE h.status = 'success'

            AND

                (h.metrics -> 'accounts'
                    ->> 'snapshot_rows')::BIGINT

                IS DISTINCT FROM

                (

                    SELECT COUNT(*)

                    FROM incremental.account_balance_history a

                    WHERE a.source_load_id = h.load_id

                )

        )

    """,

    "Late arrival count reconciliation": """

        SELECT NOT EXISTS (

            SELECT 1

            FROM incremental.load_history h

            WHERE h.status = 'success'

            AND

                (h.metrics -> 'transactions'
                    ->> 'late_arrivals')::BIGINT

                IS DISTINCT FROM

                (

                    SELECT COUNT(*)

                    FROM incremental.change_events e

                    WHERE e.load_id = h.load_id

                    AND e.dataset_name = 'transactions'

                    AND e.is_late_arrival = TRUE

                )

        )

    """,

    "Valid load completion timestamps": """

        SELECT NOT EXISTS (

            SELECT 1

            FROM incremental.load_history

            WHERE status <> 'success'

            OR completed_at IS NULL

            OR completed_at < started_at

        )

    """

}


def run_incremental_checks(connection):

    passed = 0

    failed = 0

    print("\nStarting incremental validation...\n")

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

    print("\n--- Incremental Validation Summary ---")

    print(f"Total checks: {len(CHECKS)}")

    print(f"Passed: {passed}")

    print(f"Failed: {failed}")

    if failed:

        raise RuntimeError(

            f"{failed} incremental checks failed."

        )

    print("\nIncremental validation successful!")


def validate_incremental():

    engine = get_engine()

    try:

        with engine.begin() as connection:

            connection.execute(text(

                "SELECT pg_advisory_xact_lock(42001)"

            ))

            run_incremental_checks(connection)

    finally:

        engine.dispose()


if __name__ == "__main__":

    validate_incremental()
