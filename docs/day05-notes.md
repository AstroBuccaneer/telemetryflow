# Day 5: PostgreSQL and Table Design

## Goal
Install PostgreSQL (Postgres.app), create the `telemetryflow` database, and design the first three tables.

## Why a database?
It enforces rules, lets many tools query the same data, and scales to millions of rows. A CSV accepts anything; a database can refuse bad data.

## Tables
| Table | Purpose | Rules |
|-------|---------|-------|
| satellites | Reference list of monitored satellites | Strict |
| raw_telemetry | Exactly what arrived, all TEXT | None (raw accepts everything) |
| processed_telemetry | Cleaned, typed data | Strict |

## Key design choices
- `measured_at` instead of `timestamp` (avoids clashing with the SQL type name)
- Composite primary key `(satellite_id, measured_at)`: no duplicate readings
- `NUMERIC(p,s)` for exact measurements; `TIMESTAMPTZ` for UTC time
- The schema file drops and rebuilds tables, so it's safe to re-run

## Constraint tests
| Test | Blocked by | Type |
|------|-----------|------|
| SAT-004 with orbit HEO | satellites_orbit_type_check | CHECK |
| Telemetry from SAT-999 | processed_telemetry_satellite_id_fkey | FOREIGN KEY |
| Same reading inserted twice | processed_telemetry_pkey | PRIMARY KEY |

Constraint names follow `table_column_type` (_check, _fkey, _pkey).

## Time zones
Midnight UTC on Jan 1 displayed as `2025-12-31 19:00:00-05`: same moment, shown in Eastern Time (UTC−5).
Store in UTC, display in local time.