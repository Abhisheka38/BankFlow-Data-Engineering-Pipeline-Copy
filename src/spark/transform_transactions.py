
from pyspark.sql import functions as F

from pyspark.sql.window import Window

from src.spark.config import BASE_DIR

from src.spark.schemas import TRANSACTION_SCHEMA


def read_transactions(spark, path):

    return (

        spark.read

        .option("header", True)

        .option("mode", "PERMISSIVE")

        .option(
            "timestampFormat",
            "yyyy-MM-dd HH:mm:ss"
        )

        .option(
            "columnNameOfCorruptRecord",
            "_corrupt_record"
        )

        .schema(TRANSACTION_SCHEMA)

        .csv(str(path))

    )


def clean_transactions(df):

    for column in [

        "transaction_id",
        "account_id",
        "branch_id",
        "currency"

    ]:

        df = df.withColumn(
            column,
            F.upper(F.trim(F.col(column)))
        )

    for column in [

        "transaction_type",
        "transaction_status",
        "channel"

    ]:

        df = df.withColumn(
            column,
            F.initcap(F.trim(F.col(column)))
        )

    df = df.withColumn(

        "channel",

        F.when(
            F.upper(F.col("channel")) == "ATM",
            F.lit("ATM")
        ).otherwise(F.col("channel"))

    )

    return df


def apply_business_rules(df):

    required_columns = [

        "transaction_id",
        "account_id",
        "branch_id",
        "transaction_timestamp",
        "transaction_type",
        "amount",
        "currency",
        "channel",
        "transaction_status"

    ]

    missing = F.lit(False)

    for column in required_columns:

        missing = missing | F.col(column).isNull()

        if column not in [

            "amount",
            "transaction_timestamp"

        ]:

            missing = missing | (
                F.trim(F.col(column)) == ""
            )

    duplicate_window = Window.partitionBy(
        "transaction_id"
    )

    df = df.withColumn(

        "duplicate_count",

        F.count("*").over(duplicate_window)

    )

    return df.withColumn(

        "rejection_reason",

        F.when(

            F.col("_corrupt_record").isNotNull(),

            "Malformed CSV record"

        ).when(

            missing,

            "Missing mandatory field"

        ).when(

            F.col("duplicate_count") > 1,

            "Duplicate transaction ID"

        ).when(

            F.col("amount") <= 0,

            "Invalid transaction amount"

        ).when(

            ~F.col("transaction_type").isin(
                "Credit",
                "Debit"
            ),

            "Invalid transaction type"

        ).when(

            ~F.col("transaction_status").isin(
                "Successful",
                "Pending",
                "Failed"
            ),

            "Invalid transaction status"

        ).when(

            ~F.col("channel").isin(

                "ATM",
                "Mobile Banking",
                "Online Banking",
                "Branch"

            ),

            "Invalid transaction channel"

        ).when(

            F.col("currency") != "LKR",

            "Invalid currency"

        ).otherwise(

            F.lit(None).cast("string")

        )

    )


def validate_references(spark, df):

    accounts = (

        spark.read

        .option("header", True)

        .csv(
            str(
                BASE_DIR / "data/sample/accounts.csv"
            )
        )

        .select(
            F.col("account_id").alias("valid_account_id")
        )

        .distinct()

    )

    branches = (

        spark.read

        .option("header", True)

        .csv(
            str(
                BASE_DIR / "data/sample/branches.csv"
            )
        )

        .select(
            F.col("branch_id").alias("valid_branch_id")
        )

        .distinct()

    )

    df = df.join(

        F.broadcast(accounts),

        df.account_id == accounts.valid_account_id,

        "left"

    )

    df = df.join(

        F.broadcast(branches),

        df.branch_id == branches.valid_branch_id,

        "left"

    )

    df = df.withColumn(

        "rejection_reason",

        F.when(

            F.col("rejection_reason").isNotNull(),

            F.col("rejection_reason")

        ).when(

            F.col("valid_account_id").isNull(),

            "Unknown account ID"

        ).when(

            F.col("valid_branch_id").isNull(),

            "Unknown branch ID"

        )

    )

    return df.drop(

        "valid_account_id",

        "valid_branch_id"

    )


def add_derived_columns(df):

    return (

        df.withColumn(

            "transaction_date",

            F.to_date("transaction_timestamp")

        )

        .withColumn(

            "transaction_year",

            F.year("transaction_timestamp")

        )

        .withColumn(

            "transaction_month",

            F.month("transaction_timestamp")

        )

        .withColumn(

            "signed_amount",

            F.when(

                F.col("transaction_type") == "Credit",

                F.col("amount")

            ).otherwise(

                -F.col("amount")

            ).cast("decimal(18,2)")

        )

        .withColumn(

            "realized_amount",

            F.when(

                F.col("transaction_status") == "Successful",

                F.col("signed_amount")

            ).otherwise(

                F.lit(0)

            ).cast("decimal(18,2)")

        )

    )


def transform_transactions(spark, df):

    df = clean_transactions(df)

    df = apply_business_rules(df)

    df = validate_references(spark, df)

    rejected = df.filter(

        F.col("rejection_reason").isNotNull()

    )

    clean = df.filter(

        F.col("rejection_reason").isNull()

    )

    clean = clean.drop(

        "_corrupt_record",

        "duplicate_count",

        "rejection_reason"

    )

    clean = add_derived_columns(clean)

    return clean, rejected
