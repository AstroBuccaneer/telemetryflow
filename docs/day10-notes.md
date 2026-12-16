# Day 10: Streamlit Monitoring Dashboard

## Goal
Build a web dashboard showing pipeline results: KPIs, alerts, telemetry trends, fleet status, pipeline health, and data quality.

## Key concepts
- **Streamlit:** turns a Python script into a web app, with no HTML or JavaScript.
- **Rerun model:** Streamlit reruns the whole script on every click, so queries are cached.
- **Read-only dashboard:** the pipeline writes, the dashboard displays.
- **Fixed colors per satellite:** SAT-002 is always orange, so viewers never mix up satellites.

## Dashboard sections
| Section | Shows |
|---------|-------|
| KPI row | Satellites monitored, records processed, pipeline runs (ok/failed), data quality issues, critical alerts |
| Operational alerts | Latest run's alerts, critical first |
| Telemetry trends | Battery, temperature, and signal over time (tabs) |
| Fleet overview | Per-satellite readings, last seen, lowest battery, average temp, missing temps |
| Pipeline health | Recent runs and average time per step |
| Data quality | Issues by check for the latest run |

## Technical notes
- `@st.cache_data(ttl=60)` caches each query result for 60 seconds.
- `::float` converts PostgreSQL NUMERIC (Python Decimal) into chartable numbers.
- `df.pivot(...)` reshapes long data (one row per reading) into wide data (one column per satellite).
- `options="-c timezone=UTC"` makes every time on the page display in UTC.
- `st.stop()` shows a friendly message if the pipeline hasn't run yet.

## Key questions
1. **Why the dashboard doesn't update instantly after a new run:** query results are cached for 60 seconds.
   The trade-off is fewer database hits versus slightly stale numbers.
2. **Is `WHERE run_id = {run_id}` a SQL injection risk?** Not here: `run_id` comes from our own database and is forced to an integer with `int()`.
   It would become one if the value came from user input (a sidebar text box, a URL parameter).
   Best practice is to use `%s` parameters anyway.
3. **SAT-003's line ends early on the battery chart:** that's the Day 2 "satellite goes silent" scenario,
   matching the Day 8 SATELLITE_SILENT alert (15 minutes of silence).