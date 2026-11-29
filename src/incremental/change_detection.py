
from src.incremental.hash_utils import (
    calculate_record_hash
)


def detect_changes(
    incoming_records,
    existing_hashes,
    primary_key
):

    inserted = []

    updated = []

    unchanged = []

    seen_ids = set()

    for record in incoming_records:

        record_id = record.get(primary_key)

        if not record_id:

            raise ValueError(
                f"Missing primary key: {primary_key}"
            )

        if record_id in seen_ids:

            raise ValueError(
                f"Duplicate incoming ID: {record_id}"
            )

        seen_ids.add(record_id)

        new_hash = calculate_record_hash(record)

        old_hash = existing_hashes.get(record_id)

        item = {

            "record_id": record_id,

            "payload": record,

            "old_hash": old_hash,

            "new_hash": new_hash

        }

        if old_hash is None:

            inserted.append(item)

        elif old_hash != new_hash:

            updated.append(item)

        else:

            unchanged.append(item)

    return {

        "inserted": inserted,

        "updated": updated,

        "unchanged": unchanged

    }
