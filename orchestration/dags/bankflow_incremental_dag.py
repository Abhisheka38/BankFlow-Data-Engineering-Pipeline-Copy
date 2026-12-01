
import os
import shlex

from pathlib import Path
from datetime import timedelta

import pendulum

from airflow.sdk import DAG

from airflow.providers.standard.operators.bash import (
    BashOperator
)

from airflow.providers.standard.operators.empty import (
    EmptyOperator
)


PROJECT_ROOT = Path(
    os.environ.get(
        "BANKFLOW_ROOT",
        str(Path(__file__).resolve().parents[2])
    )
)

BANKFLOW_PYTHON = (
    PROJECT_ROOT / ".venv" / "bin" / "python"
)


def python_command(*args):

    return "set -euo pipefail; " + shlex.join([

        str(BANKFLOW_PYTHON),

        "-u",

        *args

    ])


with DAG(

    dag_id="bankflow_incremental_validation",

    description=(
        "Validate isolated Day 8 "
        "incremental processing results"
    ),

    start_date=pendulum.datetime(
        2026, 11, 1,
        tz="Asia/Colombo"
    ),

    schedule=None,

    catchup=False,

    max_active_runs=1,

    max_active_tasks=1,

    default_args={

        "owner": "bankflow",

        "retries": 1,

        "retry_delay": timedelta(minutes=1),

        "execution_timeout": timedelta(minutes=15)

    },

    tags=["bankflow", "incremental", "cdc"]

) as dag:

    start = EmptyOperator(
        task_id="start"
    )

    check_database = BashOperator(

        task_id="check_database",

        bash_command=python_command(
            "-m",
            "src.database.connection"
        ),

        cwd=str(PROJECT_ROOT),

        do_xcom_push=False,

        skip_on_exit_code=None,

        pool="bankflow_pipeline"

    )

    validate_incremental = BashOperator(

        task_id="validate_incremental",

        bash_command=python_command(
            "-m",
            "src.validation.validate_incremental"
        ),

        cwd=str(PROJECT_ROOT),

        do_xcom_push=False,

        skip_on_exit_code=None,

        pool="bankflow_pipeline"

    )

    run_incremental_tests = BashOperator(

        task_id="run_incremental_tests",

        bash_command=python_command(
            "-m",
            "pytest",
            "tests/test_incremental.py",
            "-v"
        ),

        cwd=str(PROJECT_ROOT),

        do_xcom_push=False,

        skip_on_exit_code=None,

        pool="bankflow_pipeline"

    )

    end = EmptyOperator(
        task_id="end"
    )

    (
        start
        >> check_database
        >> validate_incremental
        >> run_incremental_tests
        >> end
    )
