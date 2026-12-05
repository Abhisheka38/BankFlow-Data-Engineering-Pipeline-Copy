
from pyspark.sql.types import (

    StructType,
    StructField,
    StringType,
    DecimalType,
    TimestampType

)


TRANSACTION_SCHEMA = StructType([

    StructField(
        "transaction_id",
        StringType(),
        True
    ),

    StructField(
        "account_id",
        StringType(),
        True
    ),

    StructField(
        "branch_id",
        StringType(),
        True
    ),

    StructField(
        "transaction_timestamp",
        TimestampType(),
        True
    ),

    StructField(
        "transaction_type",
        StringType(),
        True
    ),

    StructField(
        "amount",
        DecimalType(18, 2),
        True
    ),

    StructField(
        "currency",
        StringType(),
        True
    ),

    StructField(
        "channel",
        StringType(),
        True
    ),

    StructField(
        "transaction_status",
        StringType(),
        True
    ),

    StructField(
        "description",
        StringType(),
        True
    ),

    StructField(
        "_corrupt_record",
        StringType(),
        True
    )

])
