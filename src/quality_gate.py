import sys

import psycopg

from load import DB_CONNINFO

# The pipeline "passes" only if the latest run succeeded with few enough errors.
MAX_ERRORS = 5


def main():
    with psycopg.connect(DB_CONNINFO) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT r.run_id, r.status,
                       COUNT(i.issue_id) FILTER (WHERE i.severity = 'error') AS errors
                FROM pipeline_runs r
                LEFT JOIN data_quality_issues i ON i.run_id = r.run_id
                WHERE r.run_id = (SELECT MAX(run_id) FROM pipeline_runs)
                GROUP BY r.run_id, r.status
            """)
            row = cur.fetchone()

    if row is None:
        print("FAIL: no pipeline runs found")
        sys.exit(1)

    run_id, status, errors = row
    print(f"Latest run {run_id}: status={status}, errors={errors} (limit {MAX_ERRORS})")

    if status != "SUCCESS":
        print("FAIL: latest run did not succeed")
        sys.exit(1)
    if errors > MAX_ERRORS:
        print("FAIL: too many data quality errors")
        sys.exit(1)
    print("PASS: data quality gate")


if __name__ == "__main__":
    main()