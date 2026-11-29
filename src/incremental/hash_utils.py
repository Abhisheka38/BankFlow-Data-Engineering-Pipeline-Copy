
import hashlib
import json


def canonical_json(record):

    return json.dumps(

        record,

        sort_keys=True,

        ensure_ascii=False,

        separators=(",", ":"),

        allow_nan=False

    )


def calculate_record_hash(record):

    serialized = canonical_json(record)

    return hashlib.sha256(

        serialized.encode("utf-8")

    ).hexdigest()
