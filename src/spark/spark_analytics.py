
from pyspark.sql import functions as F

from pyspark.sql.window import Window


def create_analytics(spark, transactions):

    transactions.createOrReplaceTempView(
        "banking_transactions"
    )

    monthly_summary = spark.sql("""

        SELECT

            transaction_year,

            transaction_month,

            COUNT(*) AS transaction_count,

            SUM(
                CASE
                    WHEN transaction_status = 'Successful'
                    THEN 1 ELSE 0
                END
            ) AS successful_transactions,

            SUM(
                CASE
                    WHEN transaction_status = 'Successful'
                    AND transaction_type = 'Credit'
                    THEN amount ELSE 0
                END
            ) AS total_credits,

            SUM(
                CASE
                    WHEN transaction_status = 'Successful'
                    AND transaction_type = 'Debit'
                    THEN amount ELSE 0
                END
            ) AS total_debits,

            SUM(realized_amount) AS net_transaction_flow

        FROM banking_transactions

        GROUP BY

            transaction_year,

            transaction_month

        ORDER BY

            transaction_year,

            transaction_month

    """)

    branch_performance = spark.sql("""

        SELECT

            branch_id,

            COUNT(*) AS transaction_count,

            SUM(
                CASE
                    WHEN transaction_status = 'Successful'
                    THEN amount ELSE 0
                END
            ) AS successful_transaction_volume,

            SUM(realized_amount) AS net_transaction_flow

        FROM banking_transactions

        GROUP BY branch_id

    """)

    ranking_window = Window.orderBy(

        F.col(
            "successful_transaction_volume"
        ).desc()

    )

    branch_performance = (
        branch_performance.withColumn(

            "branch_rank",

            F.dense_rank().over(ranking_window)

        )
    )

    channel_performance = spark.sql("""

        SELECT

            channel,

            COUNT(*) AS transaction_count,

            SUM(
                CASE
                    WHEN transaction_status = 'Successful'
                    THEN 1 ELSE 0
                END
            ) AS successful_transactions,

            SUM(
                CASE
                    WHEN transaction_status = 'Failed'
                    THEN 1 ELSE 0
                END
            ) AS failed_transactions,

            ROUND(

                100.0 * SUM(
                    CASE
                        WHEN transaction_status = 'Successful'
                        THEN 1 ELSE 0
                    END
                ) / COUNT(*),

                2

            ) AS success_rate

        FROM banking_transactions

        GROUP BY channel

    """)

    account_summary = spark.sql("""

        SELECT

            account_id,

            COUNT(*) AS transaction_count,

            SUM(realized_amount) AS net_transaction_flow,

            MAX(transaction_timestamp)
                AS latest_transaction_timestamp

        FROM banking_transactions

        GROUP BY account_id

    """)

    high_value_transactions = (

        transactions.filter(

            (F.col("amount") >= 100000)

            &

            (
                F.col("transaction_status")
                == "Successful"
            )

        )

        .select(

            "transaction_id",

            "account_id",

            "branch_id",

            "transaction_timestamp",

            "transaction_type",

            "amount",

            "channel"

        )

    )

    return {

        "monthly_transaction_summary": monthly_summary,

        "branch_performance": branch_performance,

        "channel_performance": channel_performance,

        "account_transaction_summary": account_summary,

        "high_value_transactions": high_value_transactions

    }
