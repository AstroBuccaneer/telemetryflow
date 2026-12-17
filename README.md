# 🛰️ TelemetryFlow

A satellite telemetry data engineering pipeline that ingests, validates, cleans, stores, monitors, and alerts on operational data, orchestrated with Apache Airflow. **All data is synthetic.**

[View the dashboard (PDF)](docs/images/dashboard.pdf)

## Architecture

```mermaid
flowchart LR
    A[Synthetic telemetry<br>generator] --> B[Raw CSV]
    B --> C[Validate<br>5 check types]
    C --> D[Clean & transform]
    D --> E[(PostgreSQL<br>raw + processed)]
    D --> F[Alert rules]
    F --> E
    C --> E
    E --> G[Streamlit dashboard]
    H[Airflow DAG<br>hourly + retries] -.orchestrates.-> A
    H -.-> D
    H -.-> I[Quality gate]
```

## Tech stack
Python · pandas · PostgreSQL · psycopg · Apache Airflow · Streamlit · pytest · Git

## What it does
| Stage | Details |
|-------|---------|
| Generate | 3 satellites, 7 metrics, reproducible with seeds |
| Inject issues | Duplicates, invalid values, failing battery, signal loss, late batches |
| Validate | Missing values, invalid types, out-of-range, duplicates, late arrivals; error/warning severity |
| Clean | Deduplicate, type conversion, UTC timestamps, derived latency, row reconciliation |
| Load | Transactional, idempotent loads (delete-insert for raw, upsert for processed), parameterized SQL |
| Track | Every run recorded with status, per-step timing, row counts, and data quality issues |
| Alert | Low battery (warning/critical), temperature, weak signal, late data, silent satellite; grouped to prevent alert fatigue |
| Orchestrate | Airflow DAG: simulate → pipeline → quality gate, hourly with 2 retries |
| Visualize | Streamlit dashboard: KPIs, alerts, trends, fleet status, pipeline health |

## Database (7 tables)
`satellites` · `raw_telemetry` · `processed_telemetry` · `pipeline_runs` · `pipeline_metrics` · `data_quality_issues` · `telemetry_alerts`

## Results
- 170 raw records per run → 165 processed (5 duplicates removed, reconciled)
- 100% of planted issues detected: 23 data quality issues and 5 operational alerts
- 17 automated tests passing
- End-to-end pipeline run in under 100 ms locally

## Getting started
```bash
git clone https://github.com/AstroBuccaneer/telemetryflow.git
cd telemetryflow
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

createdb telemetryflow
psql -d telemetryflow -f sql/schema.sql
psql -d telemetryflow -f sql/run_tracking.sql

python src/inject_issues.py      # generate synthetic data
python src/run_pipeline.py       # run the pipeline
streamlit run src/dashboard.py   # open the dashboard
pytest -v                        # run the tests
```

Airflow runs in its own environment (Python 3.11+); see [Day 11 notes](docs/day11-notes.md).

## Build log

## Progress
- Day 1: Synthetic telemetry generator (3 satellites, 7 metrics, reproducible with a seed). [Notes](docs/day01-notes.md)

- Day 2: Injected 5 realistic data quality issues (duplicates, invalid values, failing battery, signal loss, late batches). [Notes](docs/day02-notes.md)

- Day 3: Validation layer with 4 checks and severity levels; caught all 23 planted issues. [Notes](docs/day03-notes.md)

- Day 4: Cleaning pipeline producing a processed layer (deduplication, type conversion, UTC timestamps, derived latency); reconciled 170 → 165 rows. [Notes](docs/day04-notes.md)

- Day 5: PostgreSQL schema with raw and processed layers, enforced by CHECK, FOREIGN KEY, and composite PRIMARY KEY constraints. [Notes](docs/day05-notes.md)

- Day 6: Python loader into PostgreSQL using transactions, upserts, and parameterized queries; idempotent reloads verified. [Notes](docs/day06-notes.md)

- Day 7: Pipeline orchestration script with run tracking, per-step metrics, and data quality issues stored in PostgreSQL; failure handling verified. [Notes](docs/day07-notes.md)

- Day 8: Operational alerting with thresholds, escalation, alert grouping, and silent-satellite detection; all planted scenarios detected. [Notes](docs/day08-notes.md)

- Day 9: SQL analytics using JOINs, window functions (LAG), CTEs, DISTINCT ON, time bucketing, and HAVING. [Notes](docs/day09-notes.md)

- Day 10: Streamlit monitoring dashboard with KPIs, alerts, telemetry trends, fleet status, pipeline health, and data quality. [Notes](docs/day10-notes.md) · [Dashboard (PDF)](docs/images/dashboard.pdf)

- Day 11: Apache Airflow DAG scheduling the pipeline hourly with retries and a data quality gate. [Notes](docs/day11-notes.md)

- Day 12: 17 automated pytest tests, full README with architecture diagram, and final results. [Notes](docs/day12-notes.md)