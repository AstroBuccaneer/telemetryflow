-- TelemetryFlow analytics queries (Day 9)
-- Run all:  psql -d telemetryflow -f sql/analytics.sql

-- Show times in UTC so they match the raw data (instead of your Mac's time zone).
SET TIME ZONE 'UTC';

-- Q1. Fleet overview: one row per satellite (JOIN + GROUP BY + aggregates)
\echo '\n=== Q1. Fleet overview ==='
SELECT
    s.satellite_id,
    s.name,
    s.orbit_type,
    COUNT(*)                              AS readings,
    MAX(p.measured_at)                    AS last_seen,
    MIN(p.battery_voltage)                AS lowest_battery_v,
    ROUND(AVG(p.temperature_c), 1)        AS avg_temp_c,
    COUNT(*) FILTER (WHERE p.temperature_c IS NULL) AS missing_temps
FROM satellites s
JOIN processed_telemetry p ON p.satellite_id = s.satellite_id
GROUP BY s.satellite_id, s.name, s.orbit_type
ORDER BY s.satellite_id;

-- Q2. Current status: the latest reading for each satellite (DISTINCT ON)
\echo '\n=== Q2. Latest reading per satellite ==='
SELECT DISTINCT ON (satellite_id)
    satellite_id,
    measured_at,
    battery_voltage,
    temperature_c,
    signal_strength_dbm,
    status
FROM processed_telemetry
ORDER BY satellite_id, measured_at DESC;

-- Q3. Battery change between readings for SAT-002 (window function LAG)
\echo '\n=== Q3. SAT-002 battery, reading by reading (last 12) ==='
WITH changes AS (
    SELECT
        measured_at,
        battery_voltage,
        battery_voltage - LAG(battery_voltage) OVER (ORDER BY measured_at) AS change_v
    FROM processed_telemetry
    WHERE satellite_id = 'SAT-002'
)
SELECT *
FROM changes
ORDER BY measured_at DESC
LIMIT 12;

-- Q4. Average battery per 10-minute window, one column per satellite (date_bin + FILTER)
\echo '\n=== Q4. Battery trend, 10-minute averages ==='
SELECT
    date_bin('10 minutes', measured_at, TIMESTAMPTZ '2026-01-01') AS window_start,
    ROUND(AVG(battery_voltage) FILTER (WHERE satellite_id = 'SAT-001'), 2) AS sat_001,
    ROUND(AVG(battery_voltage) FILTER (WHERE satellite_id = 'SAT-002'), 2) AS sat_002,
    ROUND(AVG(battery_voltage) FILTER (WHERE satellite_id = 'SAT-003'), 2) AS sat_003
FROM processed_telemetry
GROUP BY window_start
ORDER BY window_start;

-- Q5. Pipeline health: runs by status, and average time per step (HAVING)
\echo '\n=== Q5a. Pipeline runs by status ==='
SELECT
    status,
    COUNT(*)                                                         AS runs,
    ROUND(AVG(EXTRACT(EPOCH FROM finished_at - started_at)) * 1000)  AS avg_duration_ms
FROM pipeline_runs
GROUP BY status
ORDER BY status;

\echo '\n=== Q5b. Average time per step (steps averaging over 10 ms) ==='
SELECT
    step_name,
    COUNT(*)                   AS times_run,
    ROUND(AVG(duration_ms), 1) AS avg_ms
FROM pipeline_metrics
GROUP BY step_name
HAVING AVG(duration_ms) > 10
ORDER BY avg_ms DESC;