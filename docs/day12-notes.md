# Day 12: Automated Tests, README, and Resume

## Goal
Prove the pipeline works with automated tests, document it professionally, and write resume bullets.

## Testing
- pytest with small, made-up inputs (2–3 rows), each testing one behavior
- 17 tests across generate, validate, clean, and alerts; no database needed
- Tests encode earlier lessons: fix the field rather than drop the row, one alert per satellite, idempotency

## Bug-catching check
Changing BATTERY_CRITICAL_V from 23.0 to 20.0 made exactly one test fail
(test_low_battery_is_one_grouped_critical_alert): a 22.0 V reading became a warning instead of critical.
Tests catch threshold changes that would otherwise go unnoticed.

## Final results
- 170 raw → 165 processed per run; 23 issues and 5 alerts detected (100% of planted scenarios)
- 7 PostgreSQL tables; 3-task Airflow DAG with 2 retries and a quality gate
- 17 automated tests passing