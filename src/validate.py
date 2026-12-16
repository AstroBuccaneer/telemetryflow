from pathlib import Path
import pandas as pd

RAW_PATH = Path("data/raw/telemetry_messy.csv")
OUT_PATH = Path("data/quality/validation_issues.csv")

REQUIRED_COLUMNS = [
    "satellite_id", "timestamp", "battery_voltage", "solar_output_w",
    "temperature_c", "signal_strength_dbm", "altitude_km", "status", "received_at",
]

# Physically possible ranges. Outside these, the reading is broken, not just bad news.
VALID_RANGES = {
    "battery_voltage": (0, 40),
    "solar_output_w": (0, 5000),
    "temperature_c": (-150, 150),
    "signal_strength_dbm": (-150, 0),
    "altitude_km": (160, 2000),
}

MAX_LATENCY_MINUTES = 5


def load_raw(path):
    """Read every column as text so nothing is silently converted."""
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def make_issues(df, mask, check_name, column, severity):
    """Turn the rows selected by a mask into issue records."""
    flagged = df.loc[mask]
    return pd.DataFrame({
        "row_number": flagged.index,
        "satellite_id": flagged["satellite_id"],
        "timestamp": flagged["timestamp"],
        "check_name": check_name,
        "column": column or "",
        "value": flagged[column] if column else "",
        "severity": severity,
    })


def check_missing(df):
    """Required fields must not be blank."""
    results = []
    for column in REQUIRED_COLUMNS:
        mask = df[column].str.strip() == ""
        results.append(make_issues(df, mask, "missing_value", column, "error"))
    return results


def check_types_and_ranges(df):
    """Numeric fields must be numbers, and physically possible."""
    results = []
    for column, (low, high) in VALID_RANGES.items():
        numbers = pd.to_numeric(df[column], errors="coerce")
        not_a_number = numbers.isna() & (df[column].str.strip() != "")
        out_of_range = numbers.notna() & ~numbers.between(low, high)
        results.append(make_issues(df, not_a_number, "invalid_type", column, "error"))
        results.append(make_issues(df, out_of_range, "out_of_range", column, "error"))
    return results


def check_duplicates(df):
    """Flag every copy after the first."""
    mask = df.duplicated(keep="first")
    return [make_issues(df, mask, "duplicate_record", None, "warning")]


def check_latency(df):
    """Flag records that arrived too long after they were measured."""
    measured = pd.to_datetime(df["timestamp"], errors="coerce")
    received = pd.to_datetime(df["received_at"], errors="coerce")
    latency_minutes = (received - measured).dt.total_seconds() / 60
    mask = latency_minutes > MAX_LATENCY_MINUTES
    return [make_issues(df, mask, "late_arrival", "received_at", "warning")]


def validate(df):
    """Run every check and combine the results into one table."""
    results = (
        check_missing(df)
        + check_types_and_ranges(df)
        + check_duplicates(df)
        + check_latency(df)
    )
    return pd.concat(results, ignore_index=True)


if __name__ == "__main__":
    df = load_raw(RAW_PATH)
    issues = validate(df)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    issues.to_csv(OUT_PATH, index=False)

    print(f"Checked {len(df)} rows, found {len(issues)} issues")
    print(f"Rows with at least one issue: {issues['row_number'].nunique()}")
    print("\nIssues by check:")
    print(issues.groupby(["check_name", "severity"]).size())
    print("\nErrors:")
    print(issues[issues["severity"] == "error"].to_string(index=False))