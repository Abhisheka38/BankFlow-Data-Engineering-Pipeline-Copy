
#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

source "$SCRIPT_DIR/airflow_env.sh"

echo "Starting BankFlow Airflow..."

echo "Web interface: http://localhost:8080"

exec airflow standalone
