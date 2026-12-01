
#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

AIRFLOW_VERSION="3.4.0"

cd "$PROJECT_ROOT"

echo "Setting up BankFlow Airflow environment..."

if [ ! -x "$PROJECT_ROOT/.venv/bin/python" ]; then
    echo "BankFlow virtual environment not found."
    exit 1
fi

"$PROJECT_ROOT/.venv/bin/python" \
    -m venv "$PROJECT_ROOT/.airflow-venv"

source "$PROJECT_ROOT/.airflow-venv/bin/activate"

PYTHON_VERSION="$(python -c \
'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"

CONSTRAINT_URL="https://raw.githubusercontent.com/apache/airflow/constraints-${AIRFLOW_VERSION}/constraints-${PYTHON_VERSION}.txt"

echo "Python version: $PYTHON_VERSION"
echo "Airflow version: $AIRFLOW_VERSION"

python -m pip install --upgrade pip

python -m pip install \
    -r orchestration/requirements-airflow.txt \
    --constraint "$CONSTRAINT_URL"

python -m pip install \
    "apache-airflow==$AIRFLOW_VERSION" \
    pytest

python -m pip check

airflow version

echo "Airflow installation completed!"
