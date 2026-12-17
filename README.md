# TelemetryFlow
A satellite telemetry data engineering pipeline built with Python, pandas and PostgreSQL, using synthetic data only.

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