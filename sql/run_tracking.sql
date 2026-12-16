-- TelemetryFlow run tracking tables (Day 7)
-- Run with: psql -d telemetryflow -f sql/run_tracking.sql
-- Safe to re-run: tables are dropped and rebuilt (run history is cleared).

DROP TABLE IF EXISTS telemetry_alerts;
DROP TABLE IF EXISTS pipeline_metrics;
DROP TABLE IF EXISTS data_quality_issues;
DROP TABLE IF EXISTS pipeline_runs;

-- One row per pipeline execution.
CREATE TABLE pipeline_runs (
    run_id         BIGSERIAL    PRIMARY KEY,
    pipeline_name  VARCHAR(50)  NOT NULL,
    source_file    TEXT         NOT NULL,
    status         VARCHAR(10)  NOT NULL CHECK (status IN ('RUNNING', 'SUCCESS', 'FAILED')),
    started_at     TIMESTAMPTZ  NOT NULL DEFAULT now(),
    finished_at    TIMESTAMPTZ,
    rows_in        INTEGER,
    rows_out       INTEGER,
    issues_found   INTEGER,
    error_message  TEXT
);

-- Every validation issue, tied to the run that found it.
CREATE TABLE data_quality_issues (
    issue_id      BIGSERIAL    PRIMARY KEY,
    run_id        BIGINT       NOT NULL REFERENCES pipeline_runs (run_id),
    source_row    INTEGER,
    satellite_id  TEXT,
    measured_at   TEXT,
    check_name    VARCHAR(50)  NOT NULL,
    column_name   VARCHAR(50),
    bad_value     TEXT,
    severity      VARCHAR(10)  NOT NULL CHECK (severity IN ('error', 'warning'))
);

-- Timing and row counts for each step of each run.
CREATE TABLE pipeline_metrics (
    metric_id    BIGSERIAL     PRIMARY KEY,
    run_id       BIGINT        NOT NULL REFERENCES pipeline_runs (run_id),
    step_name    VARCHAR(50)   NOT NULL,
    duration_ms  NUMERIC(10,1) NOT NULL,
    rows_in      INTEGER,
    rows_out     INTEGER,
    recorded_at  TIMESTAMPTZ   NOT NULL DEFAULT now()
);

-- Operational alerts: one row per satellite per problem, per run (Day 8).
CREATE TABLE telemetry_alerts (
    alert_id       BIGSERIAL     PRIMARY KEY,
    run_id         BIGINT        NOT NULL REFERENCES pipeline_runs (run_id),
    satellite_id   VARCHAR(20)   NOT NULL,
    alert_type     VARCHAR(30)   NOT NULL,
    severity       VARCHAR(10)   NOT NULL CHECK (severity IN ('warning', 'critical')),
    first_seen_at  TIMESTAMPTZ   NOT NULL,
    last_seen_at   TIMESTAMPTZ   NOT NULL,
    reading_count  INTEGER       NOT NULL,
    worst_value    NUMERIC(10,2),
    threshold      NUMERIC(10,2),
    message        TEXT          NOT NULL,
    created_at     TIMESTAMPTZ   NOT NULL DEFAULT now()
);