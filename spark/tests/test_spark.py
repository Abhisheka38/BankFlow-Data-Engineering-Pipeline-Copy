
from decimal import Decimal

from datetime import datetime

import pytest

from pyspark.sql import functions as F

from src.spark.config import get_spark_session

from src.spark.schemas import TRANSACTION_SCHEMA

from src.spark.transform_transactions import (

    clean_transactions,

    apply_business_rules,

    add_derived_columns

)

from src.spark.spark_analytics import create_analytics


@pytest.fixture(scope="session")
def spark():

    session = get_spark_session("BankFlowSparkTests")

    yield session

    session.stop()


def make_row(**overrides):

    row = {

        "transaction_id": "SPTEST001",

        "account_id": "ACC000001",

        "branch_id": "BR0001",

        "transaction_timestamp": datetime(

            2025, 1, 15, 10, 30

        ),

        "transaction_type": "Credit",

        "amount": Decimal("1000.00"),

        "currency": "LKR",

        "channel": "ATM",

        "transaction_status": "Successful",

        "description": "Test transaction",

        "_corrupt_record": None

    }

    row.update(overrides)

    return row


def make_dataframe(spark, *rows):

    return spark.createDataFrame(

        list(rows),

        schema=TRANSACTION_SCHEMA

    )


def test_spark_session(spark):

    assert spark.sparkContext.master == "local[2]"


def test_schema(spark):

    df = make_dataframe(spark, make_row())

    assert df.schema["amount"].dataType.simpleString() == (

        "decimal(18,2)"

    )


def test_identifier_normalization(spark):

    df = make_dataframe(

        spark,

        make_row(account_id=" acc000001 ")

    )

    result = clean_transactions(df).first()

    assert result.account_id == "ACC000001"


def test_atm_normalization(spark):

    df = make_dataframe(

        spark,

        make_row(channel="atm")

    )

    assert clean_transactions(df).first().channel == "ATM"


def test_valid_transaction(spark):

    df = make_dataframe(spark, make_row())

    result = apply_business_rules(df).first()

    assert result.rejection_reason is None


@pytest.mark.parametrize(

    "overrides, expected",

    [

        (

            {"amount": Decimal("-100.00")},

            "Invalid transaction amount"

        ),

        (

            {"amount": Decimal("0.00")},

            "Invalid transaction amount"

        ),

        (

            {"transaction_type": "Unknown"},

            "Invalid transaction type"

        ),

        (

            {"transaction_status": "Unknown"},

            "Invalid transaction status"

        ),

        (

            {"currency": "USD"},

            "Invalid currency"

        ),

        (

            {"account_id": None},

            "Missing mandatory field"

        )

    ]

)
def test_invalid_transactions(

    spark,

    overrides,

    expected

):

    df = make_dataframe(

        spark,

        make_row(**overrides)

    )

    result = apply_business_rules(df).first()

    assert result.rejection_reason == expected


def test_duplicate_transaction_ids(spark):

    df = make_dataframe(

        spark,

        make_row(),

        make_row()

    )

    result = apply_business_rules(df)

    assert result.filter(

        F.col("rejection_reason")

        == "Duplicate transaction ID"

    ).count() == 2


def test_debit_signed_amount(spark):

    df = make_dataframe(

        spark,

        make_row(transaction_type="Debit")

    )

    result = add_derived_columns(df).first()

    assert result.signed_amount == Decimal("-1000.00")


def test_pending_realized_amount(spark):

    df = make_dataframe(

        spark,

        make_row(transaction_status="Pending")

    )

    result = add_derived_columns(df).first()

    assert result.realized_amount == Decimal("0.00")


def test_monthly_aggregation(spark):

    df = make_dataframe(

        spark,

        make_row(),

        make_row(

            transaction_id="SPTEST002",

            transaction_type="Debit",

            amount=Decimal("200.00")

        )

    )

    df = add_derived_columns(df)

    marts = create_analytics(spark, df)

    result = marts[

        "monthly_transaction_summary"

    ].first()

    assert result.transaction_count == 2

    assert result.net_transaction_flow == Decimal("800.00")
