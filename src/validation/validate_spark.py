
import json

from pyspark.sql import functions as F

from src.spark.config import (

    get_spark_session,

    SILVER_DIR,

    GOLD_DIR,

    QUARANTINE_DIR

)


def validate_spark():

    spark = get_spark_session("BankFlowSparkValidation")

    checks = []

    def check(name, condition):

        passed = bool(condition)

        checks.append(passed)

        print(

            f"[{'PASS' if passed else 'FAIL'}] {name}"

        )

    try:

        manifest = json.loads(

            (SILVER_DIR / "manifest.json").read_text()

        )

        transactions = spark.read.parquet(

            str(SILVER_DIR / "transactions")

        ).cache()

        rejected = spark.read.parquet(

            str(QUARANTINE_DIR / "transactions")

        )

        monthly = spark.read.parquet(

            str(GOLD_DIR / "monthly_transaction_summary")

        )

        branches = spark.read.parquet(

            str(GOLD_DIR / "branch_performance")

        )

        channels = spark.read.parquet(

            str(GOLD_DIR / "channel_performance")

        )

        accounts = spark.read.parquet(

            str(GOLD_DIR / "account_transaction_summary")

        )

        high_value = spark.read.parquet(

            str(GOLD_DIR / "high_value_transactions")

        )

        total = transactions.count()

        rejected_count = rejected.count()

        check(

            "Manifest status",

            manifest["status"] == "success"

        )

        check(

            "Non-empty Silver dataset",

            total > 0

        )

        check(

            "Silver record count",

            total == manifest["clean_records"]

        )

        check(

            "Rejected record count",

            rejected_count == manifest["rejected_records"]

        )

        check(

            "Input record reconciliation",

            total + rejected_count

            == manifest["input_records"]

        )

        check(

            "Unique transaction IDs",

            transactions.select(

                "transaction_id"

            ).distinct().count() == total

        )

        check(

            "Non-null transaction IDs",

            transactions.filter(

                F.col("transaction_id").isNull()

            ).count() == 0

        )

        check(

            "Positive transaction amounts",

            transactions.filter(

                F.col("amount").isNull()

                | (F.col("amount") <= 0)

            ).count() == 0

        )

        check(

            "Valid transaction types",

            transactions.filter(

                F.col("transaction_type").isNull()

                | ~F.col("transaction_type").isin(

                    "Credit", "Debit"

                )

            ).count() == 0

        )

        check(

            "Valid transaction statuses",

            transactions.filter(

                F.col("transaction_status").isNull()

                | ~F.col("transaction_status").isin(

                    "Successful", "Pending", "Failed"

                )

            ).count() == 0

        )

        expected_signed = F.when(

            F.col("transaction_type") == "Credit",

            F.col("amount")

        ).otherwise(-F.col("amount"))

        check(

            "Signed amount correctness",

            transactions.filter(

                ~F.col("signed_amount").eqNullSafe(

                    expected_signed

                )

            ).count() == 0

        )

        expected_realized = F.when(

            F.col("transaction_status") == "Successful",

            F.col("signed_amount")

        ).otherwise(F.lit(0))

        check(

            "Realized amount correctness",

            transactions.filter(

                ~F.col("realized_amount").eqNullSafe(

                    expected_realized

                )

            ).count() == 0

        )

        check(

            "Date partition correctness",

            transactions.filter(

                ~F.col("transaction_year").eqNullSafe(

                    F.year("transaction_timestamp")

                )

                |

                ~F.col("transaction_month").eqNullSafe(

                    F.month("transaction_timestamp")

                )

            ).count() == 0

        )

        for name, dataframe in [

            ("Monthly", monthly),

            ("Branch", branches),

            ("Channel", channels),

            ("Account", accounts)

        ]:

            count = dataframe.agg(

                F.sum("transaction_count")

            ).first()[0]

            check(

                f"{name} transaction reconciliation",

                count == total

            )

        silver_flow = transactions.agg(

            F.sum("realized_amount")

        ).first()[0]

        monthly_flow = monthly.agg(

            F.sum("net_transaction_flow")

        ).first()[0]

        check(

            "Monthly financial reconciliation",

            silver_flow == monthly_flow

        )

        expected_high_value = transactions.filter(

            (F.col("amount") >= 100000)

            &

            (
                F.col("transaction_status")
                == "Successful"
            )

        ).count()

        check(

            "High-value transaction reconciliation",

            high_value.count() == expected_high_value

        )

        mart_frames = {

            "monthly_transaction_summary": monthly,

            "branch_performance": branches,

            "channel_performance": channels,

            "account_transaction_summary": accounts,

            "high_value_transactions": high_value

        }

        check(

            "Gold manifest reconciliation",

            all(

                dataframe.count()

                == manifest["gold_marts"][name]

                for name, dataframe in mart_frames.items()

            )

        )

        passed = sum(checks)

        failed = len(checks) - passed

        print(f"\nTotal checks: {len(checks)}")

        print(f"Passed: {passed}")

        print(f"Failed: {failed}")

        if failed:

            raise SystemExit(1)

        print("Spark validation successful!")

    finally:

        spark.stop()


if __name__ == "__main__":

    validate_spark()
