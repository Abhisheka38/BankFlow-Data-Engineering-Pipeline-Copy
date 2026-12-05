
#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

cd "$PROJECT_ROOT"

echo "Setting up BankFlow Spark environment..."

if [ ! -x ".venv/bin/python" ]; then
    echo "BankFlow Python environment not found."
    exit 1
fi

.venv/bin/python -m venv .spark-venv

.spark-venv/bin/python -m pip install --upgrade pip

.spark-venv/bin/python -m pip install \
    -r spark/requirements-spark.txt

.spark-venv/bin/python -m pip check

.spark-venv/bin/python -c \
"import pyspark; print('PySpark version:', pyspark.__version__)"

echo "Spark installation completed!"
