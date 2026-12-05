
from pathlib import Path

from pyspark.sql import SparkSession


BASE_DIR = Path(__file__).resolve().parents[2]

SPARK_DATA_DIR = BASE_DIR / "data" / "spark"

RAW_DIR = SPARK_DATA_DIR / "raw"

SILVER_DIR = SPARK_DATA_DIR / "silver"

GOLD_DIR = SPARK_DATA_DIR / "gold"

QUARANTINE_DIR = SPARK_DATA_DIR / "quarantine"

BENCHMARK_DIR = SPARK_DATA_DIR / "benchmarks"


def get_spark_session(app_name="BankFlowSpark"):

    spark = (
        SparkSession.builder
        .appName(app_name)
        .master("local[2]")
        .config("spark.driver.memory", "1g")
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.default.parallelism", "2")
        .config("spark.sql.adaptive.enabled", "true")
        .config("spark.sql.session.timeZone", "Asia/Colombo")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.ui.port", "4040")
        .config(
            "spark.sql.parquet.compression.codec",
            "snappy"
        )
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("WARN")

    return spark


def test_spark_connection():

    spark = get_spark_session("BankFlowConnectionTest")

    try:

        print("Spark version:", spark.version)

        print(
            "Spark master:",
            spark.sparkContext.master
        )

        print(
            "Default parallelism:",
            spark.sparkContext.defaultParallelism
        )

        spark.range(1, 6).show()

        print("Spark connection successful!")

    finally:

        spark.stop()


if __name__ == "__main__":

    test_spark_connection()
