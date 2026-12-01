
import json
import os
import shlex

from datetime import timedelta
from pathlib import Path

import pendulum

from airflow.sdk import DAG, Variable

from airflow.providers.standard.operators.bash import (
    BashOperator
)

from airflow.providers.standard.operators.python import (
    PythonOperator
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

CONFIG_PATH = (
    PROJECT_ROOT
    / "orchestration"
    / "scripts"
    / "pipeline_commands.json"
)

COMMANDS = json.loads(
    CONFIG_PATH.read_text(encoding="utf-8")
)


DEFAULT_ARGS = {

    "owner": "bankflow",

    "depends_on_past": False,

    "retries": 2,

    "retry_delay": timedelta(minutes=2),

    "retry_exponential_backoff": True,

    "max_retry_delay": timedelta(minutes=10),

    "execution_timeout": timedelta(minutes=20)

}


def verify_environment():

    environment = Variable.get(
        "bankflow_environment",
        default="development"
    )

    if environment != "development":

        raise RuntimeError(
            "This DAG is restricted to synthetic "
            "development data."
        )

    if not BANKFLOW_PYTHON.is_file():

        raise FileNotFoundError(
            f"Python not found: {BANKFLOW_PYTHON}"
        )

    if not (PROJECT_ROOT / ".env").is_file():

        raise FileNotFoundError(
            "BankFlow .env file not found."
        )

    for name, args in COMMANDS.items():

        if args[0] == "-m":

            file_path = PROJECT_ROOT / (
                args[1].replace(".", "/") + ".py"
            )

        else:

            file_path = PROJECT_ROOT / args[0]

        if not file_path.is_file():

            raise FileNotFoundError(
                f"{name}: {file_path}"
            )

    print(f"Environment: {environment}")
    print(f"Project root: {PROJECT_ROOT}")
    print("Environment verification successful!")

    return environment


def create_command_task(task_id):

    args = COMMANDS[task_id]

    command = shlex.join([

        str(BANKFLOW_PYTHON),

        "-u",

        *args

    ])

    return BashOperator(

        task_id=task_id,

        bash_command="set -euo pipefail; " + command,

        cwd=str(PROJECT_ROOT),

        append_env=True,

        env={"PYTHONUNBUFFERED": "1"},

        do_xcom_push=False,

        skip_on_exit_code=None,

        pool="bankflow_pipeline"

    )


with DAG(

    dag_id="bankflow_daily_etl",

    description=(
        "End-to-end synthetic banking "
        "data engineering pipeline"
    ),

    start_date=pendulum.datetime(
        2026, 11, 1,
        tz="Asia/Colombo"
    ),

    schedule="0 2 * * *",

    catchup=False,

    max_active_runs=1,

    max_active_tasks=2,

    default_args=DEFAULT_ARGS,

    tags=["bankflow", "etl", "banking"]

) as dag:

    start = EmptyOperator(
        task_id="start"
    )

    check_environment = PythonOperator(

        task_id="check_environment",

        python_callable=verify_environment,

        pool="bankflow_pipeline"

    )

    check_database = create_command_task(
        "check_database"
    )

    generate_data = create_command_task(
        "generate_data"
    )

    ingest_bronze = create_command_task(
        "ingest_bronze"
    )

    validate_bronze = create_command_task(
        "validate_bronze"
    )

    profile_data = create_command_task(
        "profile_data"
    )

    transform_silver = create_command_task(
        "transform_silver"
    )

    validate_silver = create_command_task(
        "validate_silver"
    )

    initialize_database = create_command_task(
        "initialize_database"
    )

    load_postgresql = create_command_task(
        "load_postgresql"
    )

    validate_database = create_command_task(
        "validate_database"
    )

    refresh_analytics = create_command_task(
        "refresh_analytics"
    )

    validate_analytics = create_command_task(
        "validate_analytics"
    )

    load_warehouse = create_command_task(
        "load_warehouse"
    )

    validate_warehouse = create_command_task(
        "validate_warehouse"
    )

    load_gold = create_command_task(
        "load_gold"
    )

    validate_gold = create_command_task(
        "validate_gold"
    )

    end = EmptyOperator(
        task_id="end"
    )

    (
        start
        >> check_environment
        >> check_database
        >> generate_data
        >> ingest_bronze
        >> validate_bronze
        >> profile_data
        >> transform_silver
        >> validate_silver
        >> initialize_database
        >> load_postgresql
        >> validate_database
    )

    (
        validate_database
        >> refresh_analytics
        >> validate_analytics
        >> end
    )

    (
        validate_database
        >> load_warehouse
        >> validate_warehouse
        >> load_gold
        >> validate_gold
        >> end
    )
