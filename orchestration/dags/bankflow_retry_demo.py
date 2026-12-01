
from datetime import timedelta

import pendulum

from airflow.sdk import DAG, get_current_context

from airflow.providers.standard.operators.python import (
    PythonOperator
)

from airflow.providers.standard.operators.empty import (
    EmptyOperator
)


def simulate_temporary_failure():

    context = get_current_context()

    task_instance = context["ti"]

    attempt = task_instance.try_number

    print(f"Current attempt: {attempt}")

    if attempt == 1:

        raise RuntimeError(
            "Simulated temporary source failure."
        )

    print("Source recovered successfully.")


with DAG(

    dag_id="bankflow_retry_demo",

    description="Demonstrate automatic task retries",

    start_date=pendulum.datetime(
        2026, 11, 1,
        tz="Asia/Colombo"
    ),

    schedule=None,

    catchup=False,

    max_active_runs=1,

    tags=["bankflow", "testing", "retries"]

) as dag:

    simulate_failure = PythonOperator(

        task_id="simulate_temporary_failure",

        python_callable=simulate_temporary_failure,

        retries=1,

        retry_delay=timedelta(seconds=30),

        execution_timeout=timedelta(minutes=2)

    )

    success = EmptyOperator(
        task_id="recovery_successful"
    )

    simulate_failure >> success
