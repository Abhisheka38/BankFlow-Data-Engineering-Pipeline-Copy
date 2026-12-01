
#!/usr/bin/env bash

# Resolve project directory in both Bash and Zsh
if [ -n "${ZSH_VERSION:-}" ]; then
    SCRIPT_PATH="${(%):-%x}"
else
    SCRIPT_PATH="${BASH_SOURCE[0]}"
fi

BANKFLOW_ROOT="$(cd "$(dirname "$SCRIPT_PATH")/../.." && pwd)"

export BANKFLOW_ROOT

export BANKFLOW_PYTHON="$BANKFLOW_ROOT/.venv/bin/python"

export AIRFLOW_HOME="$BANKFLOW_ROOT/.airflow-home"

export AIRFLOW__CORE__DAGS_FOLDER="$BANKFLOW_ROOT/orchestration/dags"

export AIRFLOW__CORE__LOAD_EXAMPLES=False

export AIRFLOW__CORE__EXECUTOR=LocalExecutor

export AIRFLOW__CORE__PARALLELISM=2

export AIRFLOW__CORE__MAX_ACTIVE_TASKS_PER_DAG=2

export AIRFLOW__CORE__MAX_ACTIVE_RUNS_PER_DAG=1

export AIRFLOW__CORE__DAGS_ARE_PAUSED_AT_CREATION=True

export AIRFLOW__CORE__DEFAULT_TIMEZONE=Asia/Colombo

export AIRFLOW__DATABASE__SQL_ALCHEMY_CONN="sqlite:///$AIRFLOW_HOME/airflow.db"

export AIRFLOW__API__HOST=127.0.0.1

export AIRFLOW__API__PORT=8080

export AIRFLOW__CORE__EXECUTION_API_SERVER_URL="http://127.0.0.1:8080/execution/"

# Verify Airflow virtual environment exists
if [ ! -f "$BANKFLOW_ROOT/.airflow-venv/bin/activate" ]; then
    echo "ERROR: Airflow virtual environment not found."
    echo "Expected: $BANKFLOW_ROOT/.airflow-venv"
    return 1
fi

mkdir -p "$AIRFLOW_HOME"

source "$BANKFLOW_ROOT/.airflow-venv/bin/activate" || return 1

echo "BankFlow project: $BANKFLOW_ROOT"
echo "Airflow home: $AIRFLOW_HOME"
echo "Airflow environment activated."

