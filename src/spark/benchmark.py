
import argparse
import json

from statistics import median

from time import perf_counter

import pandas as pd

from pyspark.sql import functions as F

from src.spark.config import (

    get_spark_session,

    RAW_DIR,

    BENCHMARK_DIR

)

from src.spark.transform_transactions import (

    read_transactions

)


def pandas_benchmark(path):

    started = perf_counter()

    df = pd.read_csv(

        path,

        usecols=[

            "branch_id",

            "transaction_status",

            "amount"

        ],

        dtype={"amount": "string"}

    )

    df = df[

        df["transaction_status"] == "Successful"

    ].copy()

    # Generator guarantees exactly two decimal places.
    df["amount_cents"] = (

        df["amount"]

        .str.replace(".", "", regex=False)

        .astype("int64")

    )

    result = df.groupby(

        "branch_id"

    ).agg(

        transaction_count=("amount_cents", "size"),

        total_cents=("amount_cents", "sum")

    )

    output = {

        str(branch): (

            int(row["transaction_count"]),

            int(row["total_cents"])

        )

        for branch, row in result.iterrows()

    }

    return output, perf_counter() - started


def spark_benchmark(spark, path):

    started = perf_counter()

    df = read_transactions(spark, path)

    result = (

        df.filter(

            F.col("transaction_status") == "Successful"

        )

        .withColumn(

            "amount_cents",

            (F.col("amount") * 100).cast("long")

        )

        .groupBy("branch_id")

        .agg(

            F.count("*").alias("transaction_count"),

            F.sum("amount_cents").alias("total_cents")

        )

        .collect()

    )

    output = {

        row["branch_id"]: (

            int(row["transaction_count"]),

            int(row["total_cents"])

        )

        for row in result

    }

    return output, perf_counter() - started


def run_benchmark(repeats=3):

    if repeats < 1:

        raise ValueError("Repeats must be positive.")

    path = RAW_DIR / "transactions_large.csv"

    BENCHMARK_DIR.mkdir(

        parents=True,

        exist_ok=True

    )

    with path.open("rb") as file:

        rows = sum(1 for _ in file) - 1

    pandas_times = []

    spark_times = []

    startup_started = perf_counter()

    spark = get_spark_session(

        "BankFlowPerformanceBenchmark"

    )

    try:

        # Initialize the Spark runtime.
        spark.range(1).count()

        startup_seconds = (

            perf_counter() - startup_started

        )

        # Warm-up runs are excluded from measured trials.
        pandas_benchmark(path)

        spark_benchmark(spark, path)

        for trial in range(repeats):

            if trial % 2 == 0:

                pandas_result, pandas_time = (

                    pandas_benchmark(path)

                )

                spark_result, spark_time = (

                    spark_benchmark(spark, path)

                )

            else:

                spark_result, spark_time = (

                    spark_benchmark(spark, path)

                )

                pandas_result, pandas_time = (

                    pandas_benchmark(path)

                )

            if pandas_result != spark_result:

                raise RuntimeError(

                    "Pandas and Spark results differ."

                )

            pandas_times.append(pandas_time)

            spark_times.append(spark_time)

            print(

                f"Trial {trial + 1}: "

                f"Pandas={pandas_time:.4f}s, "

                f"Spark={spark_time:.4f}s"

            )

        result = {

            "records": rows,

            "repeats": repeats,

            "pandas_median_seconds": median(

                pandas_times

            ),

            "spark_median_seconds": median(

                spark_times

            ),

            "pandas_trial_seconds": pandas_times,

            "spark_trial_seconds": spark_times,

            "spark_startup_seconds": startup_seconds,

            "results_match": True,

            "spark_master": spark.sparkContext.master,

            "spark_version": spark.version

        }

        output = (

            BENCHMARK_DIR

            / f"benchmark_{rows}.json"

        )

        output.write_text(

            json.dumps(result, indent=4)

        )

        print(json.dumps(result, indent=4))

        print("Benchmark completed successfully!")

    finally:

        spark.stop()


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(

        "--repeats",

        type=int,

        default=3

    )

    args = parser.parse_args()

    run_benchmark(args.repeats)
