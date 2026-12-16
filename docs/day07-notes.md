# Day 7: Pipeline Run Tracking

## Goal
Combine all steps into one pipeline script that records every run: status, timing, row counts, and data quality issues.

## Key concepts
- **Observability:** run history answers "did it run, did it succeed, how long, what went wrong?"
- **Run IDs:** every issue and metric links back to the run that produced it.
- **Two connections:** an autocommit tracker saves run records immediately; the data connection is one transaction.
  A failed load rolls back the data, but the FAILED record survives.

## New tables
| Table | Stores |
|-------|--------|
| pipeline_runs | One row per run: status, times, row counts, error message |
| data_quality_issues | Day 3 validation issues, tagged with run_id |
| pipeline_metrics | Duration and row counts per step per run |

## Results
| Run | Status | Notes |
|-----|--------|-------|
| 1 | SUCCESS | 170 in, 165 out, 23 issues |
| 2 | FAILED | FileNotFoundError (input hidden on purpose), ~1 ms |
| 3 | SUCCESS | 170 in, 165 out, 23 issues |

## Check-yourself answers
1. **Run 2's record survived** because it was written through the autocommit tracker connection, so there was nothing to roll back.
   A 1 ms failure usually means a setup problem, not a data problem.
2. **Logs vs current truth:** `data_quality_issues` is a logbook, so it grows every run (23 for run 1, 23 for run 3; none for run 2).
   `processed_telemetry` holds each reading exactly once; growth there would mean duplicates.
3. **Slowest step on my machine: load (32.0 ms).** It's the only step that leaves Python: ~360 inserts, round trips, and a commit to disk.
   The bottleneck differs by machine, which is why metrics are recorded instead of assumed. A future optimization is bulk loading with `COPY`.