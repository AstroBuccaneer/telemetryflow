# Day 11: Scheduling with Apache Airflow

## Goal
Run the pipeline automatically every hour with Airflow, with retries and a data quality gate.

## Key concepts
- **Orchestration:** run steps in order, on a schedule, with retries and visibility.
- **DAG:** simulate_downlink → run_pipeline → quality_gate
- **Retries:** 2 retries, 1 minute apart; safe because the pipeline is idempotent (Days 4 and 6).
- **Quality gate:** fails the run if the latest pipeline run failed or had more than 5 errors.
- **Separate environments:** Airflow (Python 3.12, `~/airflow-venv`) orchestrates; the pipeline runs with the project's `.venv` (Python 3.9).

## Setup
- Airflow 3.4.1 installed with the official constraint file (requires Python 3.11+; 3.15 not supported yet)
- `AIRFLOW_HOME=~/airflow`; DAGs folder points to the project's `dags/` folder
- `airflow dags test telemetryflow` ran clean; `airflow standalone` serves the web interface at localhost:8080

## Key questions
1. **catchup=True:** would queue a run for every missed hour since Dec 1 (~380 runs).
   Useful when each run processes its own time period; not here.
2. **Gate failure (MAX_ERRORS = 2):** quality_gate fails, retries twice (3 attempts), then the run is marked failed.
   Bad data is stopped and someone is notified.
3. **Why two environments:** Airflow needs Python 3.11+ and pins hundreds of packages that could break the project's tested dependencies.
   Airflow is the conductor and calls the project's own Python to run the code.