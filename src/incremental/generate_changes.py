
from copy import deepcopy

from datetime import datetime, timedelta

from decimal import Decimal


def next_ids(records, key, prefix, width, count):

    numbers = [

        int(row[key][len(prefix):])

        for row in records

        if row[key].startswith(prefix)

        and row[key][len(prefix):].isdigit()

    ]

    maximum = max(numbers, default=0)

    return [

        f"{prefix}{maximum + i:0{width}d}"

        for i in range(1, count + 1)

    ]


def set_transaction_date(record, timestamp):

    record["transaction_timestamp"] = (
        timestamp.isoformat(sep="T")
    )

    record["transaction_date"] = (
        timestamp.date().isoformat()
    )

    record["transaction_year"] = timestamp.year

    record["transaction_month"] = timestamp.month


def set_transaction_status(record, status):

    record["transaction_status"] = status

    amount = Decimal(str(record["amount"]))

    signed = (

        amount

        if record["transaction_type"] == "Credit"

        else -amount

    )

    record["signed_amount"] = format(signed, ".2f")

    record["realized_amount"] = format(

        signed if status == "Successful"

        else Decimal("0"),

        ".2f"

    )


def generate_changes(source):

    result = deepcopy(source)

    customers = result["customers"]

    transactions = result["transactions"]

    accounts = result["accounts"]

    if (

        len(customers) < 20

        or len(transactions) < 30

        or len(accounts) < 25

    ):

        raise ValueError(
            "Insufficient source records for simulation."
        )

    # 1. Modify 20 existing customers.

    for customer in customers[:20]:

        customer["city"] = (

            "Negombo"

            if customer.get("city") != "Negombo"

            else "Colombo"

        )

    # 2. Insert 10 synthetic customers.

    customer_ids = next_ids(

        customers,

        "customer_id",

        "CUST",

        5,

        10

    )

    for index, customer_id in enumerate(
        customer_ids
    ):

        new_customer = deepcopy(
            customers[index]
        )

        new_customer["customer_id"] = customer_id

        new_customer["first_name"] = "Synthetic"

        new_customer["last_name"] = (
            f"Customer{index + 1}"
        )

        new_customer["full_name"] = (
            f"Synthetic Customer{index + 1}"
        )

        customers.append(new_customer)

    # 3. Modify 30 existing transactions.

    for transaction in transactions[:30]:

        new_status = (

            "Pending"

            if transaction["transaction_status"]
            == "Successful"

            else "Successful"

        )

        set_transaction_status(
            transaction,
            new_status
        )

    # 4. Insert 100 new transactions.

    transaction_ids = next_ids(

        transactions,

        "transaction_id",

        "TXN",

        7,

        100

    )

    latest_timestamp = max(

        datetime.fromisoformat(
            row["transaction_timestamp"]
        )

        for row in transactions

    )

    account_dates = {

        row["account_id"]: datetime.fromisoformat(
            row["opened_date"]
        )

        for row in accounts

    }

    late_candidates = [

        row for row in transactions

        if account_dates[row["account_id"]]
        <= datetime.fromisoformat(
            row["transaction_timestamp"]
        )
        < latest_timestamp

    ]

    if not late_candidates:

        raise ValueError(
            "No suitable historical transactions."
        )

    for index, transaction_id in enumerate(
        transaction_ids
    ):

        if index < 10:

            template = late_candidates[
                index % len(late_candidates)
            ]

            timestamp = datetime.fromisoformat(
                template["transaction_timestamp"]
            )

        else:

            template = transactions[
                index % len(transactions)
            ]

            timestamp = max(

                latest_timestamp,

                account_dates[
                    template["account_id"]
                ]

            ) + timedelta(minutes=index + 1)

        new_transaction = deepcopy(template)

        new_transaction["transaction_id"] = (
            transaction_id
        )

        set_transaction_date(
            new_transaction,
            timestamp
        )

        set_transaction_status(
            new_transaction,
            "Successful"
        )

        transactions.append(new_transaction)

    # 5. Modify 25 account balances.

    for account in accounts[:25]:

        balance = (

            Decimal(str(account["current_balance"]))

            + Decimal("5000.00")

        )

        account["current_balance"] = format(
            balance,
            ".2f"
        )

        if balance < 10000:

            category = "Low"

        elif balance < 100000:

            category = "Medium"

        elif balance < 1000000:

            category = "High"

        else:

            category = "Very High"

        account["balance_category"] = category

    return result
