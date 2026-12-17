from datetime import datetime, timedelta
from pathlib import Path

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

# The project folder is one level above this dags/ folder.
PROJECT_DIR = Path(__file__).resolve().parents[1]

# Run each step with the PROJECT's Python (its .venv), not Airflow's.
# Airflow only orchestrates; the pipeline keeps its own dependencies.
PYTHON = PROJECT_DIR / ".venv" / "bin" / "python"


def step(script):
    return f'cd "{PROJECT_DIR}" && "{PYTHON}" src/{script}'


default_args = {
    "owner": "telemetryflow",
    "retries": 2,                         # try again twice if a step fails
    "retry_delay": timedelta(minutes=1),  # wait 1 minute between tries
}

with DAG(
    dag_id="telemetryflow",
    description="Simulate a telemetry downlink, run the pipeline, enforce a quality gate",
    schedule="@hourly",
    start_date=datetime(2026, 12, 1),
    catchup=False,                        # don't backfill every missed hour since Dec 1
    default_args=default_args,
    tags=["telemetryflow"],
) as dag:

    simulate_downlink = BashOperator(
        task_id="simulate_downlink",
        bash_command=step("inject_issues.py"),
    )

    run_pipeline = BashOperator(
        task_id="run_pipeline",
        bash_command=step("run_pipeline.py"),
    )

    quality_gate = BashOperator(
        task_id="quality_gate",
        bash_command=step("quality_gate.py"),
    )

    simulate_downlink >> run_pipeline >> quality_gate