
import argparse
import json

from datetime import datetime

from sqlalchemy import text

from src.database.connection import get_engine

from src.incremental.hash_utils import (
    canonical_json
)

from src.incremental.change_detection import (
    detect_changes
)

from src.incremental.generate_changes import (
    generate_changes
)


DATASETS = {

    "customers": "customer_id",

    "transactions": "transaction_id",

    "accounts": "account_id"

}


def read_source(connection):

    source_load = connection.execute(text("""

        SELECT load_id, source_silver_batch

        FROM silver.load_history

        WHERE status = 'success'

        ORDER BY load_id DESC

        LIMIT 1

    """)).mappings().first()

    if source_load is None:

        raise RuntimeError(
            "No successful Silver load found."
        )

    source = {}

    for dataset, primary_key in DATASETS.items():

        rows = connection.execute(text(f"""

            SELECT row_to_json(s)::TEXT

            FROM silver.{dataset} s

            ORDER BY {primary_key}

        """)).scalars().all()

        source[dataset] = [

            json.loads(

                row,

                parse_float=str

            )

            for row in rows

        ]

        print(

            f"[SOURCE] {dataset}: "

            f"{len(source[dataset])} records"

        )

    return source_load, source


def read_existing_hashes(connection, dataset):

    if dataset not in ("customers", "transactions"):

        raise ValueError(
            f"Unsupported dataset: {dataset}"
        )

    primary_key = DATASETS[dataset]

    rows = connection.execute(text(f"""

        SELECT {primary_key}, record_hash

        FROM incremental.{dataset}

    """)).all()

    return {

        record_id: record_hash

        for record_id, record_hash in rows

    }


def read_watermark(connection, dataset):

    return connection.execute(text("""

        SELECT last_event_timestamp

        FROM incremental.pipeline_watermarks

        WHERE dataset_name = :dataset

    """), {

        "dataset": dataset

    }).scalar_one_or_none()


def upsert_customer(
    connection,
    item,
    load_id,
    loaded_at
):

    connection.execute(text("""

        INSERT INTO incremental.customers (

            customer_id,

            payload,

            record_hash,

            first_loaded_at,

            last_modified_at,

            last_load_id

        )

        VALUES (

            :record_id,

            CAST(:payload AS JSONB),

            :record_hash,

            :loaded_at,

            :loaded_at,

            :load_id

        )

        ON CONFLICT (customer_id)

        DO UPDATE SET

            payload = EXCLUDED.payload,

            record_hash = EXCLUDED.record_hash,

            last_modified_at =
                EXCLUDED.last_modified_at,

            last_load_id = EXCLUDED.last_load_id

        WHERE incremental.customers.record_hash

            IS DISTINCT FROM EXCLUDED.record_hash

    """), {

        "record_id": item["record_id"],

        "payload": canonical_json(item["payload"]),

        "record_hash": item["new_hash"],

        "loaded_at": loaded_at,

        "load_id": load_id

    })


def upsert_transaction(
    connection,
    item,
    load_id,
    loaded_at
):

    connection.execute(text("""

        INSERT INTO incremental.transactions (

            transaction_id,

            transaction_timestamp,

            payload,

            record_hash,

            first_loaded_at,

            last_modified_at,

            last_load_id

        )

        VALUES (

            :record_id,

            :transaction_timestamp,

            CAST(:payload AS JSONB),

            :record_hash,

            :loaded_at,

            :loaded_at,

            :load_id

        )

        ON CONFLICT (transaction_id)

        DO UPDATE SET

            transaction_timestamp =
                EXCLUDED.transaction_timestamp,

            payload = EXCLUDED.payload,

            record_hash = EXCLUDED.record_hash,

            last_modified_at =
                EXCLUDED.last_modified_at,

            last_load_id = EXCLUDED.last_load_id

        WHERE incremental.transactions.record_hash

            IS DISTINCT FROM EXCLUDED.record_hash

    """), {

        "record_id": item["record_id"],

        "transaction_timestamp":
            datetime.fromisoformat(

                item["payload"][
                    "transaction_timestamp"
                ]

        ),

        "payload": canonical_json(item["payload"]),

        "record_hash": item["new_hash"],

        "loaded_at": loaded_at,

        "load_id": load_id

    })


def maintain_customer_history(
    connection,
    item,
    load_id,
    loaded_at
):

    current = connection.execute(text("""

        SELECT version_number, record_hash

        FROM incremental.dim_customer_history

        WHERE customer_id = :customer_id

        AND is_current = TRUE

        FOR UPDATE

    """), {

        "customer_id": item["record_id"]

    }).mappings().first()

    if current is None:

        version_number = 1

    elif current["record_hash"] == item["new_hash"]:

        return

    else:

        version_number = (

            current["version_number"] + 1

        )

        connection.execute(text("""

            UPDATE incremental.dim_customer_history

            SET

                valid_to = :loaded_at,

                is_current = FALSE

            WHERE customer_id = :customer_id

            AND is_current = TRUE

        """), {

            "loaded_at": loaded_at,

            "customer_id": item["record_id"]

        })

    connection.execute(text("""

        INSERT INTO incremental.dim_customer_history (

            customer_id,

            version_number,

            payload,

            record_hash,

            valid_from,

            valid_to,

            is_current,

            source_load_id

        )

        VALUES (

            :customer_id,

            :version_number,

            CAST(:payload AS JSONB),

            :record_hash,

            :loaded_at,

            NULL,

            TRUE,

            :load_id

        )

    """), {

        "customer_id": item["record_id"],

        "version_number": version_number,

        "payload": canonical_json(item["payload"]),

        "record_hash": item["new_hash"],

        "loaded_at": loaded_at,

        "load_id": load_id

    })


def record_change_event(
    connection,
    dataset,
    item,
    operation,
    load_id,
    loaded_at,
    watermark
):

    is_late_arrival = False

    if (

        dataset == "transactions"

        and operation == "INSERT"

        and watermark is not None

    ):

        event_time = datetime.fromisoformat(

            item["payload"][
                "transaction_timestamp"
            ]

        )

        is_late_arrival = event_time < watermark

    connection.execute(text("""

        INSERT INTO incremental.change_events (

            load_id,

            dataset_name,

            record_id,

            operation,

            old_hash,

            new_hash,

            event_timestamp,

            is_late_arrival

        )

        VALUES (

            :load_id,

            :dataset,

            :record_id,

            :operation,

            :old_hash,

            :new_hash,

            :loaded_at,

            :is_late_arrival

        )

    """), {

        "load_id": load_id,

        "dataset": dataset,

        "record_id": item["record_id"],

        "operation": operation,

        "old_hash": item["old_hash"],

        "new_hash": item["new_hash"],

        "loaded_at": loaded_at,

        "is_late_arrival": is_late_arrival

    })

    return is_late_arrival


def update_watermark(
    connection,
    dataset,
    batch_id,
    source_load_id,
    load_id,
    loaded_at,
    event_timestamp=None
):

    connection.execute(text("""

        INSERT INTO incremental.pipeline_watermarks (

            dataset_name,

            last_batch_id,

            last_source_silver_load_id,

            last_event_timestamp,

            last_successful_load_id,

            updated_at

        )

        VALUES (

            :dataset,

            :batch_id,

            :source_load_id,

            :event_timestamp,

            :load_id,

            :loaded_at

        )

        ON CONFLICT (dataset_name)

        DO UPDATE SET

            last_batch_id = EXCLUDED.last_batch_id,

            last_source_silver_load_id =
                EXCLUDED.last_source_silver_load_id,

            last_event_timestamp = GREATEST(

                incremental.pipeline_watermarks
                    .last_event_timestamp,

                EXCLUDED.last_event_timestamp

            ),

            last_successful_load_id =
                EXCLUDED.last_successful_load_id,

            updated_at = EXCLUDED.updated_at

    """), {

        "dataset": dataset,

        "batch_id": batch_id,

        "source_load_id": source_load_id,

        "event_timestamp": event_timestamp,

        "load_id": load_id,

        "loaded_at": loaded_at

    })


def save_account_snapshots(
    connection,
    accounts,
    load_id,
    loaded_at
):

    records = []

    for account in accounts:

        records.append({

            "account_id": account["account_id"],

            "customer_id": account["customer_id"],

            "branch_id": account["branch_id"],

            "account_type": account["account_type"],

            "account_status":
                account["account_status"],

            "current_balance":
                account["current_balance"],

            "snapshot_timestamp": loaded_at,

            "load_id": load_id

        })

    if records:

        connection.execute(text("""

            INSERT INTO
                incremental.account_balance_history (

                    account_id,

                    snapshot_timestamp,

                    customer_id,

                    branch_id,

                    account_type,

                    account_status,

                    current_balance,

                    source_load_id

                )

            VALUES (

                :account_id,

                :snapshot_timestamp,

                :customer_id,

                :branch_id,

                :account_type,

                :account_status,

                :current_balance,

                :load_id

            )

        """), records)

    return len(records)


def process_dataset(
    connection,
    dataset,
    records,
    load_id,
    loaded_at
):

    existing_hashes = read_existing_hashes(

        connection,

        dataset

    )

    watermark = read_watermark(

        connection,

        dataset

    )

    changes = detect_changes(

        records,

        existing_hashes,

        DATASETS[dataset]

    )

    late_arrivals = 0

    for group, operation in [

        ("inserted", "INSERT"),

        ("updated", "UPDATE")

    ]:

        for item in changes[group]:

            if dataset == "customers":

                upsert_customer(

                    connection,

                    item,

                    load_id,

                    loaded_at

                )

                maintain_customer_history(

                    connection,

                    item,

                    load_id,

                    loaded_at

                )

            else:

                upsert_transaction(

                    connection,

                    item,

                    load_id,

                    loaded_at

                )

            late = record_change_event(

                connection,

                dataset,

                item,

                operation,

                load_id,

                loaded_at,

                watermark

            )

            late_arrivals += int(late)

    metrics = {

        "input_rows": len(records),

        "inserted": len(changes["inserted"]),

        "updated": len(changes["updated"]),

        "unchanged": len(changes["unchanged"]),

        "late_arrivals": late_arrivals

    }

    if metrics["input_rows"] != (

        metrics["inserted"]

        + metrics["updated"]

        + metrics["unchanged"]

    ):

        raise RuntimeError(
            "Change count reconciliation failed."
        )

    print(f"\n--- {dataset.upper()} ---")

    for key, value in metrics.items():

        print(f"{key}: {value}")

    return metrics


def load_incremental(simulate=False):

    from src.validation.validate_incremental import (
        run_incremental_checks
    )

    engine = get_engine()

    print("\nStarting incremental pipeline...\n")

    try:

        with engine.begin() as connection:

            connection.execute(text(

                "SELECT pg_advisory_xact_lock(42001)"

            ))

            source_load, source = read_source(
                connection
            )

            source_load_id = source_load["load_id"]

            baseline_id = (
                f"silver-{source_load_id}-baseline"
            )

            batch_type = (

                "simulation"

                if simulate

                else "baseline"

            )

            batch_id = (

                f"silver-{source_load_id}-simulation-v1"

                if simulate

                else baseline_id

            )

            previous = connection.execute(text("""

                SELECT load_id

                FROM incremental.load_history

                WHERE batch_id = :batch_id

                AND status = 'success'

            """), {

                "batch_id": batch_id

            }).scalar_one_or_none()

            if previous is not None:

                print(

                    f"[SKIP] Batch already processed: "

                    f"{batch_id}"

                )

                return

            latest = connection.execute(text("""

                SELECT source_silver_load_id

                FROM incremental.load_history

                WHERE status = 'success'

                ORDER BY load_id DESC

                LIMIT 1

            """)).scalar_one_or_none()

            # Keep this demonstration isolated to one
            # Silver source snapshot.

            if (

                latest is not None

                and latest != source_load_id

            ):

                raise RuntimeError(

                    "Silver source has changed. "

                    "Use a fresh incremental demo "

                    "environment before rebaselining."

                )

            if simulate:

                baseline = connection.execute(text("""

                    SELECT COUNT(*)

                    FROM incremental.load_history

                    WHERE batch_id = :batch_id

                    AND status = 'success'

                """), {

                    "batch_id": baseline_id

                }).scalar_one()

                if baseline != 1:

                    raise RuntimeError(

                        "Run the baseline load first."

                    )

                source = generate_changes(source)

            loaded_at = connection.execute(text(

                "SELECT clock_timestamp()"

            )).scalar_one()

            load_id = connection.execute(text("""

                INSERT INTO incremental.load_history (

                    batch_id,

                    source_silver_load_id,

                    batch_type,

                    started_at,

                    status

                )

                VALUES (

                    :batch_id,

                    :source_load_id,

                    :batch_type,

                    :loaded_at,

                    'running'

                )

                RETURNING load_id

            """), {

                "batch_id": batch_id,

                "source_load_id": source_load_id,

                "batch_type": batch_type,

                "loaded_at": loaded_at

            }).scalar_one()

            metrics = {}

            for dataset in [

                "customers",

                "transactions"

            ]:

                metrics[dataset] = process_dataset(

                    connection,

                    dataset,

                    source[dataset],

                    load_id,

                    loaded_at

                )

                event_timestamp = None

                if dataset == "transactions":

                    event_timestamp = max(

                        (

                            datetime.fromisoformat(

                                row[
                                    "transaction_timestamp"
                                ]

                            )

                            for row in source[dataset]

                        ),

                        default=None

                    )

                update_watermark(

                    connection,

                    dataset,

                    batch_id,

                    source_load_id,

                    load_id,

                    loaded_at,

                    event_timestamp

                )

            snapshot_count = save_account_snapshots(

                connection,

                source["accounts"],

                load_id,

                loaded_at

            )

            metrics["accounts"] = {

                "snapshot_rows": snapshot_count

            }

            update_watermark(

                connection,

                "accounts",

                batch_id,

                source_load_id,

                load_id,

                loaded_at

            )

            connection.execute(text("""

                UPDATE incremental.load_history

                SET

                    completed_at = clock_timestamp(),

                    metrics = CAST(:metrics AS JSONB),

                    status = 'success'

                WHERE load_id = :load_id

            """), {

                "metrics": json.dumps(metrics),

                "load_id": load_id

            })

            run_incremental_checks(connection)

        print("\n--- Incremental Loading Summary ---")

        print(f"Batch ID: {batch_id}")

        print(f"Load ID: {load_id}")

        print(f"Account snapshots: {snapshot_count}")

        print(

            "\nIncremental loading committed "

            "successfully!"

        )

    except Exception:

        print(

            "\nIncremental loading failed. "

            "Uncommitted changes were rolled back."

        )

        raise

    finally:

        engine.dispose()


if __name__ == "__main__":

    parser = argparse.ArgumentParser(

        description="BankFlow incremental pipeline"

    )

    parser.add_argument(

        "--simulate",

        action="store_true",

        help="Process simulated banking changes"

    )

    args = parser.parse_args()

    load_incremental(simulate=args.simulate)
