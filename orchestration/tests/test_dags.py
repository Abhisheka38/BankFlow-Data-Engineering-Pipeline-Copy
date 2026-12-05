
import json

from pathlib import Path

import pytest

from airflow.dag_processing.dagbag import DagBag

PROJECT_ROOT = Path(
    __file__
).resolve().parents[2]

DAGS_FOLDER = (
    PROJECT_ROOT / "orchestration" / "dags"
)

CONFIG_PATH = (
    PROJECT_ROOT
    / "orchestration"
    / "scripts"
    / "pipeline_commands.json"
)


@pytest.fixture(scope="module")
def dag_bag():

    return DagBag(
        dag_folder=str(DAGS_FOLDER)
    )


def test_no_import_errors(dag_bag):

    assert dag_bag.import_errors == {}


@pytest.mark.parametrize(

    "dag_id",

    [

        "bankflow_daily_etl",

        "bankflow_incremental_validation",

        "bankflow_retry_demo"

    ]

)
def test_dag_exists(dag_bag, dag_id):

    assert dag_id in dag_bag.dags


@pytest.mark.parametrize(

    "dag_id, expected_tasks",

    [

        ("bankflow_daily_etl", 19),

        ("bankflow_incremental_validation", 5),

        ("bankflow_retry_demo", 2)

    ]

)
def test_task_counts(
    dag_bag,
    dag_id,
    expected_tasks
):

    dag = dag_bag.dags[dag_id]

    assert len(dag.tasks) == expected_tasks


def test_main_dag_catchup_disabled(dag_bag):

    dag = dag_bag.dags["bankflow_daily_etl"]

    assert dag.catchup is False


def test_main_dag_max_active_runs(dag_bag):

    dag = dag_bag.dags["bankflow_daily_etl"]

    assert dag.max_active_runs == 1


def test_main_dag_retry_policy(dag_bag):

    dag = dag_bag.dags["bankflow_daily_etl"]

    task = dag.get_task("load_postgresql")

    assert task.retries == 2


def test_bronze_validation_dependency(dag_bag):

    dag = dag_bag.dags["bankflow_daily_etl"]

    task = dag.get_task("validate_bronze")

    assert "ingest_bronze" in (
        task.upstream_task_ids
    )


def test_silver_loading_quality_gate(dag_bag):

    dag = dag_bag.dags["bankflow_daily_etl"]

    task = dag.get_task("load_postgresql")

    upstream = dag.get_task(
        "initialize_database"
    )

    assert "initialize_database" in (
        task.upstream_task_ids
    )

    assert "validate_silver" in (
        upstream.upstream_task_ids
    )


def test_warehouse_quality_gate(dag_bag):

    dag = dag_bag.dags["bankflow_daily_etl"]

    task = dag.get_task("load_gold")

    assert "validate_warehouse" in (
        task.upstream_task_ids
    )


def test_gold_validation_dependency(dag_bag):

    dag = dag_bag.dags["bankflow_daily_etl"]

    task = dag.get_task("validate_gold")

    assert "load_gold" in (
        task.upstream_task_ids
    )


def test_final_task_dependencies(dag_bag):

    dag = dag_bag.dags["bankflow_daily_etl"]

    task = dag.get_task("end")

    assert {

        "validate_analytics",

        "validate_gold"

    } == task.upstream_task_ids


def test_incremental_validation_dependency(
    dag_bag
):

    dag = dag_bag.dags[
        "bankflow_incremental_validation"
    ]

    task = dag.get_task(
        "run_incremental_tests"
    )

    assert "validate_incremental" in (
        task.upstream_task_ids
    )


def test_retry_demo_configuration(dag_bag):

    dag = dag_bag.dags["bankflow_retry_demo"]

    task = dag.get_task(
        "simulate_temporary_failure"
    )

    assert task.retries == 1


def test_command_modules_exist():

    commands = json.loads(
        CONFIG_PATH.read_text()
    )

    for name, args in commands.items():

        if args[0] == "-m":

            path = PROJECT_ROOT / (

                args[1].replace(".", "/")
                + ".py"

            )

        else:

            path = PROJECT_ROOT / args[0]

        assert path.is_file(), (

            f"Missing command {name}: {path}"

        )


def test_bankflow_python_exists():

    python_path = (
        PROJECT_ROOT
        / ".venv"
        / "bin"
        / "python"
    )

    assert python_path.is_file()


def test_etl_tasks_use_pipeline_pool(dag_bag):

    dag = dag_bag.dags["bankflow_daily_etl"]

    for task in dag.tasks:

        if task.task_id not in ("start", "end"):

            assert task.pool == "bankflow_pipeline"


def test_spark_dag_exists(dag_bag):

    assert "bankflow_spark_processing" in dag_bag.dags


def test_spark_dag_task_count(dag_bag):

    dag = dag_bag.dags["bankflow_spark_processing"]

    assert len(dag.tasks) == 5


def test_spark_dag_dependencies(dag_bag):

    dag = dag_bag.dags["bankflow_spark_processing"]

    assert (

        "generate_large_data"

        in dag.get_task(

            "run_spark_pipeline"

        ).upstream_task_ids

    )

    assert (

        "run_spark_pipeline"

        in dag.get_task(

            "validate_spark"

        ).upstream_task_ids

    )


def test_spark_dag_resource_configuration(dag_bag):

    dag = dag_bag.dags["bankflow_spark_processing"]

    assert dag.max_active_runs == 1

    for task_id in [

        "generate_large_data",

        "run_spark_pipeline",

        "validate_spark"

    ]:

        assert dag.get_task(task_id).pool == (

            "bankflow_pipeline"

        )


def test_spark_python_exists():

    python_path = (

        PROJECT_ROOT

        / ".spark-venv"

        / "bin"

        / "python"

    )

    assert python_path.is_file()
