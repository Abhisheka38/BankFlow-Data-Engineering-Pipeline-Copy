
import json

from datetime import datetime, timezone

from time import perf_counter

from pyspark import StorageLevel

from src.spark.config import (

    get_spark_session,

    RAW_DIR,

    SILVER_DIR,

    GOLD_DIR,

    QUARANTINE_DIR

)

from src.spark.transform_transactions import (

    read_transactions,

    transform_transactions

)

from src.spark.spark_analytics import create_analytics


def run_pipeline():

    spark = get_spark_session("BankFlowSparkPipeline")

    started = perf_counter()

    source = RAW_DIR / "transactions_large.csv"

    manifest_path = SILVER_DIR / "manifest.json"

    SILVER_DIR.mkdir(parents=True, exist_ok=True)

    # Remove previous success marker before rebuilding.
    manifest_path.unlink(missing_ok=True)

    clean = None

    rejected = None

    raw = None

    try:

        if not source.is_file():

            raise FileNotFoundError(source)

        raw = read_transactions(spark, source)

        raw = raw.persist(StorageLevel.MEMORY_AND_DISK)

        input_count = raw.count()

        print(f"Input records: {input_count:,}")

        if input_count == 0:

            raise ValueError("Empty source dataset.")

        clean, rejected = transform_transactions(

            spark,

            raw

        )

        clean = clean.persist(

            StorageLevel.MEMORY_AND_DISK

        )

        rejected = rejected.persist(

            StorageLevel.MEMORY_AND_DISK

        )

        clean_count = clean.count()

        rejected_count = rejected.count()

        print(f"Clean records: {clean_count:,}")

        print(f"Rejected records: {rejected_count:,}")

        if input_count != clean_count + rejected_count:

            raise RuntimeError(

                "Record reconciliation failed."

            )

        if clean_count == 0:

            raise RuntimeError("No valid transactions.")

        clean.write.mode(

            "overwrite"

        ).partitionBy(

            "transaction_year",

            "transaction_month"

        ).parquet(

            str(SILVER_DIR / "transactions")

        )

        rejected.write.mode(

            "overwrite"

        ).parquet(

            str(QUARANTINE_DIR / "transactions")

        )

        print("Silver and quarantine outputs written.")

        analytics = create_analytics(spark, clean)

        mart_counts = {}

        for name, dataframe in analytics.items():

            dataframe.write.mode(

                "overwrite"

            ).parquet(

                str(GOLD_DIR / name)

            )

            count = spark.read.parquet(

                str(GOLD_DIR / name)

            ).count()

            mart_counts[name] = count

            print(f"[GOLD] {name}: {count:,} rows")

        elapsed = perf_counter() - started

        manifest = {

            "project": "BankFlow",

            "engine": "PySpark",

            "spark_version": spark.version,

            "source": source.name,

            "processed_at": datetime.now(

                timezone.utc

            ).isoformat(),

            "input_records": input_count,

            "clean_records": clean_count,

            "rejected_records": rejected_count,

            "gold_marts": mart_counts,

            "processing_seconds": round(elapsed, 3),

            "status": "success"

        }

        temporary_manifest = SILVER_DIR / "manifest.tmp"

        temporary_manifest.write_text(

            json.dumps(manifest, indent=4),

            encoding="utf-8"

        )

        temporary_manifest.replace(manifest_path)

        print(f"Processing time: {elapsed:.2f} seconds")

        print("Spark pipeline completed successfully!")

    finally:

        for dataframe in [raw, clean, rejected]:

            if dataframe is not None:

                dataframe.unpersist()

        spark.stop()


if __name__ == "__main__":

    run_pipeline()
