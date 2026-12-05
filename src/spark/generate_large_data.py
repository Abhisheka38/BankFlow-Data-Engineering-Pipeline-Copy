
import argparse
import csv
import random

from datetime import datetime, timedelta

from src.spark.config import BASE_DIR, RAW_DIR


FIELDS = [

    "transaction_id",
    "account_id",
    "branch_id",
    "transaction_timestamp",
    "transaction_type",
    "amount",
    "currency",
    "channel",
    "transaction_status",
    "description"

]


def generate_transactions(rows=100_000):

    if rows < 1:
        raise ValueError("Rows must be positive.")

    rng = random.Random(42)

    accounts_path = (
        BASE_DIR / "data" / "sample" / "accounts.csv"
    )

    with accounts_path.open(
        newline="",
        encoding="utf-8"
    ) as file:

        accounts = list(csv.DictReader(file))

    if not accounts:
        raise ValueError("No source accounts found.")

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    output_path = RAW_DIR / "transactions_large.csv"

    temporary_path = RAW_DIR / "transactions_large.tmp"

    start_date = datetime(2025, 1, 1)

    with temporary_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=FIELDS
        )

        writer.writeheader()

        for i in range(1, rows + 1):

            account = rng.choice(accounts)

            transaction_type = rng.choice(
                ["Credit", "Debit"]
            )

            timestamp = start_date + timedelta(
                seconds=rng.randint(
                    0,
                    365 * 24 * 60 * 60 - 1
                )
            )

            amount_cents = rng.randint(
                100,
                50_000_000
            )

            amount = (
                f"{amount_cents // 100}."
                f"{amount_cents % 100:02d}"
            )

            writer.writerow({

                "transaction_id": f"SPTXN{i:010d}",

                "account_id": account["account_id"],

                "branch_id": account["branch_id"],

                "transaction_timestamp": (
                    timestamp.strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )
                ),

                "transaction_type": transaction_type,

                "amount": amount,

                "currency": "LKR",

                "channel": rng.choice([

                    "ATM",
                    "Mobile Banking",
                    "Online Banking",
                    "Branch"

                ]),

                "transaction_status": rng.choices(

                    ["Successful", "Pending", "Failed"],

                    weights=[90, 5, 5],

                    k=1

                )[0],

                "description": (
                    f"Synthetic {transaction_type} transaction"
                )

            })

            if i % 100_000 == 0:

                print(f"Generated {i:,} records")

    temporary_path.replace(output_path)

    print(f"Total records: {rows:,}")

    print(f"Output: {output_path}")

    print(
        f"File size: "
        f"{output_path.stat().st_size / 1_000_000:.2f} MB"
    )

    return output_path


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--rows",
        type=int,
        default=100_000
    )

    args = parser.parse_args()

    generate_transactions(args.rows)
