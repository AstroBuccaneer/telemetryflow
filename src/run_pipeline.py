import time

import psycopg

from alerts import detect_alerts
from clean import clean
from load import DB_CONNINFO, build_insert, load_processed_table, load_raw_table, to_db_rows
from validate import RAW_PATH, load_raw, validate

PIPELINE_NAME = "telemetryflow_batch"

ISSUE_COLUMNS = [
    "run_id", "source_row", "satellite_id", "measured_at",
    "check_name", "column_name", "bad_value", "severity",
]

ALERT_COLUMNS = [
    "run_id", "satellite_id", "alert_type", "severity", "first_seen_at",
    "last_seen_at", "reading_count", "worst_value", "threshold", "message",
]


def start_run(tracker, source_file):
    """Create a RUNNING record and return its run_id."""
    with tracker.cursor() as cur:
        cur.execute(
            "INSERT INTO pipeline_runs (pipeline_name, source_file, status) "
            "VALUES (%s, %s, 'RUNNING') RETURNING run_id",
            (PIPELINE_NAME, source_file),
        )
        return cur.fetchone()[0]


def finish_run(tracker, run_id, status, rows_in=None, rows_out=None,
               issues_found=None, error_message=None):
    """Mark the run SUCCESS or FAILED and record the totals."""
    with tracker.cursor() as cur:
        cur.execute(
            "UPDATE pipeline_runs SET status = %s, finished_at = now(), rows_in = %s, "
            "rows_out = %s, issues_found = %s, error_message = %s WHERE run_id = %s",
            (status, rows_in, rows_out, issues_found, error_message, run_id),
        )


def record_metric(tracker, run_id, step_name, started, rows_in, rows_out):
    """Save how long a step took and how many rows went in and out."""
    duration_ms = round((time.perf_counter() - started) * 1000, 1)
    with tracker.cursor() as cur:
        cur.execute(
            "INSERT INTO pipeline_metrics (run_id, step_name, duration_ms, rows_in, rows_out) "
            "VALUES (%s, %s, %s, %s, %s)",
            (run_id, step_name, duration_ms, rows_in, rows_out),
        )
    print(f"  {step_name:<9} {duration_ms:>8} ms   rows in: {rows_in}   rows out: {rows_out}")


def save_issues(conn, run_id, issues):
    """Store the validation issues table from Day 3 in the database."""
    df = issues.rename(columns={
        "row_number": "source_row",
        "timestamp": "measured_at",
        "column": "column_name",
        "value": "bad_value",
    })
    df.insert(0, "run_id", run_id)
    with conn.cursor() as cur:
        cur.executemany(build_insert("data_quality_issues", ISSUE_COLUMNS),
                        to_db_rows(df, ISSUE_COLUMNS))


def save_alerts(conn, run_id, alerts):
    """Store this run's alerts in the database."""
    if alerts.empty:
        return
    df = alerts.copy()
    df.insert(0, "run_id", run_id)
    with conn.cursor() as cur:
        cur.executemany(build_insert("telemetry_alerts", ALERT_COLUMNS),
                        to_db_rows(df, ALERT_COLUMNS))


def run():
    # The tracker connection commits every statement immediately (autocommit),
    # so the run record survives even if the data load fails and rolls back.
    with psycopg.connect(DB_CONNINFO, autocommit=True) as tracker:
        run_id = start_run(tracker, RAW_PATH.name)
        print(f"Run {run_id} started")
        try:
            started = time.perf_counter()
            raw_df = load_raw(RAW_PATH)
            record_metric(tracker, run_id, "extract", started, None, len(raw_df))

            started = time.perf_counter()
            issues = validate(raw_df)
            record_metric(tracker, run_id, "validate", started, len(raw_df), len(issues))

            started = time.perf_counter()
            processed_df, summary = clean(raw_df.copy())
            record_metric(tracker, run_id, "clean", started, len(raw_df), len(processed_df))

            started = time.perf_counter()
            alerts = detect_alerts(processed_df)
            record_metric(tracker, run_id, "alerts", started, len(processed_df), len(alerts))

            started = time.perf_counter()
            with psycopg.connect(DB_CONNINFO) as conn:
                load_raw_table(conn, raw_df, RAW_PATH.name)
                load_processed_table(conn, processed_df)
                save_issues(conn, run_id, issues)
                save_alerts(conn, run_id, alerts)
            record_metric(tracker, run_id, "load", started, len(processed_df), len(processed_df))

            finish_run(tracker, run_id, "SUCCESS", len(raw_df), len(processed_df), len(issues))
            print(f"Run {run_id} SUCCESS: {len(raw_df)} rows in, {len(processed_df)} rows out, "
                  f"{len(issues)} issues, {len(alerts)} alerts")
        except Exception as exc:
            finish_run(tracker, run_id, "FAILED", error_message=f"{type(exc).__name__}: {exc}")
            print(f"Run {run_id} FAILED: {exc}")
            raise


if __name__ == "__main__":
    run()