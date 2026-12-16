import pandas as pd
import psycopg
import streamlit as st

from load import DB_CONNINFO

# Fixed color per satellite, so SAT-002 is always orange on every chart.
SATELLITE_COLORS = ["#257de0", "#f47230", "#00b894"]  # SAT-001, SAT-002, SAT-003

st.set_page_config(page_title="TelemetryFlow", page_icon="🛰️", layout="wide")


@st.cache_data(ttl=60)
def query(sql):
    """Run a SQL query and return the result as a DataFrame (cached for 60 seconds)."""
    # options sets this connection's time zone to UTC, so every time on the page matches the data.
    with psycopg.connect(DB_CONNINFO, options="-c timezone=UTC") as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            columns = [col.name for col in cur.description]
            return pd.DataFrame(cur.fetchall(), columns=columns)


def trend_chart(column, label):
    """Line chart of one measurement over time, one line per satellite."""
    df = query(f"""
        SELECT measured_at, satellite_id, {column}::float AS value
        FROM processed_telemetry
        ORDER BY measured_at
    """)
    wide = df.pivot(index="measured_at", columns="satellite_id", values="value")
    st.line_chart(wide, color=SATELLITE_COLORS, x_label="Time (UTC)", y_label=label)


# ---------- Header ----------
st.title("🛰️ TelemetryFlow")
st.caption("Satellite telemetry pipeline monitoring. Synthetic data only.")

latest_run = query("""
    SELECT run_id, rows_out, issues_found, finished_at
    FROM pipeline_runs
    WHERE status = 'SUCCESS'
    ORDER BY run_id DESC
    LIMIT 1
""")

if latest_run.empty:
    st.warning("No successful pipeline runs yet. Run `python src/run_pipeline.py` first.")
    st.stop()

run = latest_run.iloc[0]
run_id = int(run["run_id"])

# ---------- KPI row ----------
runs = query("SELECT status, COUNT(*) AS n FROM pipeline_runs GROUP BY status")
run_counts = dict(zip(runs["status"], runs["n"]))
alerts = query(f"""
    SELECT satellite_id, alert_type, severity, message, first_seen_at
    FROM telemetry_alerts
    WHERE run_id = {run_id}
    ORDER BY CASE severity WHEN 'critical' THEN 0 ELSE 1 END, satellite_id
""")
satellites = query("SELECT COUNT(*) AS n FROM satellites WHERE is_active")

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Satellites monitored", int(satellites["n"].iloc[0]))
col2.metric("Records processed", int(run["rows_out"]))
col3.metric("Pipeline runs", f"{run_counts.get('SUCCESS', 0)} ok / {run_counts.get('FAILED', 0)} failed")
col4.metric("Data quality issues", int(run["issues_found"]))
col5.metric("Critical alerts", int((alerts["severity"] == "critical").sum()))

st.caption(f"Showing pipeline run {run_id}, finished {run['finished_at']:%Y-%m-%d %H:%M} UTC")

# ---------- Alerts ----------
st.subheader("🚨 Operational alerts")
if alerts.empty:
    st.success("No alerts in the latest run.")
else:
    st.dataframe(alerts, hide_index=True, width="stretch")

# ---------- Trends ----------
st.subheader("📈 Telemetry trends")
tab_battery, tab_temp, tab_signal = st.tabs(["Battery voltage", "Temperature", "Signal strength"])
with tab_battery:
    trend_chart("battery_voltage", "Volts")
with tab_temp:
    trend_chart("temperature_c", "°C")
with tab_signal:
    trend_chart("signal_strength_dbm", "dBm")

# ---------- Fleet overview ----------
st.subheader("🛰️ Fleet overview")
fleet = query("""
    SELECT s.satellite_id, s.name, s.orbit_type,
           COUNT(*)                                        AS readings,
           MAX(p.measured_at)                              AS last_seen,
           MIN(p.battery_voltage)::float                   AS lowest_battery_v,
           ROUND(AVG(p.temperature_c), 1)::float           AS avg_temp_c,
           COUNT(*) FILTER (WHERE p.temperature_c IS NULL) AS missing_temps
    FROM satellites s
    JOIN processed_telemetry p ON p.satellite_id = s.satellite_id
    GROUP BY s.satellite_id, s.name, s.orbit_type
    ORDER BY s.satellite_id
""")
st.dataframe(fleet, hide_index=True, width="stretch")

# ---------- Pipeline health ----------
st.subheader("⚙️ Pipeline health")
left, right = st.columns(2)
with left:
    st.markdown("**Recent runs**")
    recent = query("""
        SELECT run_id, status, rows_in, rows_out, issues_found,
               ROUND(EXTRACT(EPOCH FROM finished_at - started_at) * 1000)::int AS duration_ms,
               error_message
        FROM pipeline_runs
        ORDER BY run_id DESC
        LIMIT 10
    """)
    st.dataframe(recent, hide_index=True, width="stretch")
with right:
    st.markdown("**Average time per step (ms)**")
    steps = query("""
        SELECT step_name, ROUND(AVG(duration_ms), 1)::float AS avg_ms
        FROM pipeline_metrics
        GROUP BY step_name
    """)
    st.bar_chart(steps, x="step_name", y="avg_ms", x_label="Step", y_label="Milliseconds",
                 color=SATELLITE_COLORS[0])

# ---------- Data quality ----------
st.subheader("🧪 Data quality (latest run)")
issues = query(f"""
    SELECT check_name, severity, COUNT(*) AS issues
    FROM data_quality_issues
    WHERE run_id = {run_id}
    GROUP BY check_name, severity
    ORDER BY issues DESC
""")
st.dataframe(issues, hide_index=True, width="stretch")