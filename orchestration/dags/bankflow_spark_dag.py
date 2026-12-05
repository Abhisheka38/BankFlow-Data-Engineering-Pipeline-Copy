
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

ENV_SCRIPT = (

    PROJECT_ROOT

    / "spark"

    / "scripts"

    / "spark_env.sh"

)


def spark_command(*args):

    return (

        "set -euo pipefail; "

        + "source "

        + shlex.quote(str(ENV_SCRIPT))

        + "; "

        + shlex.join(["python", "-u", *args])

    )


def create_spark_task(task_id, *args):

    return BashOperator(

        task_id=task_id,

        bash_command=spark_command(*args),

        cwd=str(PROJECT_ROOT),

        do_xcom_push=False,

        skip_on_exit_code=None,

        pool="bankflow_pipeline"

    )


with DAG(

    dag_id="bankflow_spark_processing",

    description=(

        "Large-scale synthetic banking "

        "transaction processing with PySpark"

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

        "execution_timeout": timedelta(minutes=30)

    },

    tags=["bankflow", "spark", "big-data"]

) as dag:

    start = EmptyOperator(

        task_id="start"

    )

    generate_data = create_spark_task(

        "generate_large_data",

        "-m",

        "src.spark.generate_large_data",

        "--rows",

        "100000"

    )

    process_data = create_spark_task(

        "run_spark_pipeline",

        "-m",

        "src.spark.run_spark_pipeline"

    )

    validate_data = create_spark_task(

        "validate_spark",

        "-m",

        "src.validation.validate_spark"

    )

    end = EmptyOperator(

        task_id="end"

    )

    (

        start

        >> generate_data

        >> process_data

        >> validate_data

        >> end

    )
