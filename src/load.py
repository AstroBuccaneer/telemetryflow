import os
import psycopg
from clean import clean
from validate import RAW_PATH, load_raw

# Connection settings come from an environment variable, never hard-coded passwords.
DB_CONNINFO = os.environ.get("TELEMETRYFLOW_DB", "dbname=telemetryflow")

RAW_COLUMNS = [
    "satellite_id", "measured_at", "battery_voltage", "solar_output_w",
    "temperature_c", "signal_strength_dbm", "altitude_km", "status",
    "received_at", "source_file",
]

PROCESSED_COLUMNS = [
    "satellite_id", "measured_at", "battery_voltage", "solar_output_w",
    "temperature_c", "signal_strength_dbm", "altitude_km", "status",
    "received_at", "latency_seconds", "is_late",
]


def to_db_rows(df, columns):
    """Convert a DataFrame into plain Python rows. NaN becomes None (SQL NULL)."""
    subset = df[columns].astype(object)
    subset = subset.where(subset.notna(), None)
    return list(subset.itertuples(index=False, name=None))


def build_insert(table, columns):
    """Build 'INSERT INTO table (a, b) VALUES (%s, %s)'."""
    column_list = ", ".join(columns)
    placeholders = ", ".join(["%s"] * len(columns))
    return f"INSERT INTO {table} ({column_list}) VALUES ({placeholders})"


def load_raw_table(conn, raw_df, source_file):
    """Replace this file's rows in raw_telemetry, so reloading never doubles data."""
    df = raw_df.rename(columns={"timestamp": "measured_at"})
    df["source_file"] = source_file
    rows = to_db_rows(df, RAW_COLUMNS)
    with conn.cursor() as cur:
        cur.execute("DELETE FROM raw_telemetry WHERE source_file = %s", (source_file,))
        deleted = cur.rowcount
        cur.executemany(build_insert("raw_telemetry", RAW_COLUMNS), rows)
    return deleted, len(rows)


def load_processed_table(conn, processed_df):
    """Upsert: insert new readings, update readings that already exist."""
    df = processed_df.rename(columns={"timestamp": "measured_at"})
    rows = to_db_rows(df, PROCESSED_COLUMNS)
    updates = ", ".join(f"{c} = EXCLUDED.{c}" for c in PROCESSED_COLUMNS[2:])
    sql = (
        build_insert("processed_telemetry", PROCESSED_COLUMNS)
        + f" ON CONFLICT (satellite_id, measured_at) DO UPDATE SET {updates}"
    )
    with conn.cursor() as cur:
        cur.executemany(sql, rows)
    return len(rows)


def count_rows(conn, table):
    with conn.cursor() as cur:
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        return cur.fetchone()[0]


if __name__ == "__main__":
    raw_df = load_raw(RAW_PATH)
    processed_df, summary = clean(raw_df.copy())

    # Everything inside this block is one transaction:
    # it all commits together, or (on any error) nothing is saved.
    with psycopg.connect(DB_CONNINFO) as conn:
        deleted, inserted = load_raw_table(conn, raw_df, RAW_PATH.name)
        upserted = load_processed_table(conn, processed_df)
        raw_total = count_rows(conn, "raw_telemetry")
        processed_total = count_rows(conn, "processed_telemetry")

    print(f"raw_telemetry: deleted {deleted} old rows, inserted {inserted}, table now has {raw_total}")
    print(f"processed_telemetry: upserted {upserted}, table now has {processed_total}")