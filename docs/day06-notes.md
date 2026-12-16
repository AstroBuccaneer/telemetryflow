# Day 6: Loading Data into PostgreSQL

## Goal
Load raw data into `raw_telemetry` and cleaned data into `processed_telemetry` with Python, safely re-runnable.

## Key concepts
- **psycopg:** Python driver for PostgreSQL.
- **Transactions:** all changes commit together or none do, so there are no half-loaded datasets.
- **Safe reloads:** raw uses delete-then-insert per source file; processed uses upsert (`ON CONFLICT ... DO UPDATE`).
- **NaN vs NULL:** pandas NaN is converted to None so PostgreSQL stores a true NULL.
- **`%s` placeholders:** values are passed separately from SQL text, which prevents SQL injection.
- **Environment variable for the connection:** no credentials in code or GitHub.

## Results
- First load: 170 raw rows, 165 processed rows.
- SQL check: SAT-001 = 60, SAT-002 = 60, SAT-003 = 45 readings; lowest battery 21.96 V (SAT-002).

## Check-yourself answers
1. **Second run:** raw deleted 170 and inserted 170; processed updated 165 existing rows. Totals unchanged, so the loader is idempotent.
2. **3 NULL temperatures:** the bad values blanked on Day 4, stored as true SQL NULL. Without NaN → None, PostgreSQL would store 'NaN' and `IS NULL` would return 0.
3. **Raw keeps the evidence:** ERR / N/A / sensor_fault are preserved as text. IDs 331/334/337 because BIGSERIAL never reuses numbers; the second load used IDs 171–340.