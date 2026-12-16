# TelemetryFlow
A satellite telemetry data engineering pipeline built with Python, pandas and PostgreSQL, using synthetic data only.

## Progress
- Day 1: Synthetic telemetry generator (3 satellites, 7 metrics, reproducible with a seed).

- Day 2: Injected 5 realistic data quality issues (duplicates, invalid values, failing battery, signal loss, late batches).

- Day 3: Validation layer with 4 checks and severity levels; caught all 23 planted issues.