
import pytest

from sqlalchemy import text

from src.database.connection import get_engine

from src.incremental.hash_utils import (
    calculate_record_hash
)

from src.incremental.change_detection import (
    detect_changes
)

from src.validation.validate_incremental import (
    CHECKS
)


def test_hash_is_deterministic():

    record = {

        "customer_id": "CUST00001",

        "city": "Colombo"

    }

    assert (

        calculate_record_hash(record)

        == calculate_record_hash(record)

    )


def test_hash_key_order_independence():

    first = {"id": 1, "city": "Colombo"}

    second = {"city": "Colombo", "id": 1}

    assert (

        calculate_record_hash(first)

        == calculate_record_hash(second)

    )


def test_hash_detects_modified_record():

    first = {"id": 1, "city": "Colombo"}

    second = {"id": 1, "city": "Negombo"}

    assert (

        calculate_record_hash(first)

        != calculate_record_hash(second)

    )


def test_hash_length():

    assert len(

        calculate_record_hash({"id": 1})

    ) == 64


def test_detect_insert():

    records = [{"id": "1", "city": "Colombo"}]

    result = detect_changes(

        records,

        {},

        "id"

    )

    assert len(result["inserted"]) == 1

    assert len(result["updated"]) == 0


def test_detect_update():

    old = {"id": "1", "city": "Colombo"}

    new = {"id": "1", "city": "Negombo"}

    result = detect_changes(

        [new],

        {"1": calculate_record_hash(old)},

        "id"

    )

    assert len(result["updated"]) == 1


def test_detect_unchanged():

    record = {"id": "1", "city": "Colombo"}

    result = detect_changes(

        [record],

        {"1": calculate_record_hash(record)},

        "id"

    )

    assert len(result["unchanged"]) == 1


def test_duplicate_incoming_id():

    records = [

        {"id": "1"},

        {"id": "1"}

    ]

    with pytest.raises(ValueError):

        detect_changes(records, {}, "id")


def test_missing_primary_key():

    with pytest.raises(ValueError):

        detect_changes(

            [{"city": "Colombo"}],

            {},

            "id"

        )


def test_empty_incoming_batch():

    result = detect_changes([], {}, "id")

    assert result == {

        "inserted": [],

        "updated": [],

        "unchanged": []

    }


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
def test_incremental_quality(
    engine,
    check_name,
    query
):

    with engine.begin() as connection:

        connection.execute(text(

            "SELECT pg_advisory_xact_lock(42001)"

        ))

        result = connection.execute(

            text(query)

        ).scalar_one_or_none()

        assert result is True, check_name


def test_simulation_customer_changes(engine):

    with engine.connect() as connection:

        metrics = connection.execute(text("""

            SELECT metrics

            FROM incremental.load_history

            WHERE batch_type = 'simulation'

            AND status = 'success'

            ORDER BY load_id DESC

            LIMIT 1

        """)).scalar_one()

        assert metrics["customers"]["inserted"] == 10

        assert metrics["customers"]["updated"] == 20


def test_simulation_transaction_changes(engine):

    with engine.connect() as connection:

        metrics = connection.execute(text("""

            SELECT metrics

            FROM incremental.load_history

            WHERE batch_type = 'simulation'

            AND status = 'success'

            ORDER BY load_id DESC

            LIMIT 1

        """)).scalar_one()

        assert metrics["transactions"]["inserted"] == 100

        assert metrics["transactions"]["updated"] == 30


def test_late_arriving_transactions(engine):

    with engine.connect() as connection:

        count = connection.execute(text("""

            SELECT COUNT(*)

            FROM incremental.change_events

            WHERE is_late_arrival = TRUE

            AND load_id = (

                SELECT MAX(load_id)

                FROM incremental.load_history

                WHERE batch_type = 'simulation'

            )

        """)).scalar_one()

        assert count == 10


def test_scd_type_2_history(engine):

    with engine.connect() as connection:

        count = connection.execute(text("""

            SELECT COUNT(*)

            FROM incremental.dim_customer_history

            WHERE is_current = FALSE

        """)).scalar_one()

        assert count == 20


def test_account_balance_changes(engine):

    with engine.connect() as connection:

        count = connection.execute(text("""

            WITH changes AS (

                SELECT

                    account_id,

                    current_balance,

                    LAG(current_balance) OVER (

                        PARTITION BY account_id

                        ORDER BY snapshot_timestamp

                    ) AS previous_balance

                FROM incremental.account_balance_history

            )

            SELECT COUNT(*)

            FROM changes

            WHERE current_balance - previous_balance

                = 5000

        """)).scalar_one()

        assert count == 25
