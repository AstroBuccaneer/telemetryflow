from pathlib import Path
import pandas as pd
from validate import RAW_PATH, VALID_RANGES, MAX_LATENCY_MINUTES, load_raw

OUT_PATH = Path("data/processed/telemetry_processed.csv")


def remove_duplicates(df):
    """Keep the first copy of each record; return how many were removed."""
    before = len(df)
    df = df.drop_duplicates(keep="first").reset_index(drop=True)
    return df, before - len(df)


def standardize_text(df):
    """Trim spaces and use consistent capitals so 'sat-001 ' matches 'SAT-001'."""
    df["satellite_id"] = df["satellite_id"].str.strip().str.upper()
    df["status"] = df["status"].str.strip().str.upper()
    return df


def convert_numbers(df):
    """Turn text into numbers. Bad or impossible values become empty (NaN)."""
    nulled = {}
    for column, (low, high) in VALID_RANGES.items():
        numbers = pd.to_numeric(df[column], errors="coerce")
        numbers = numbers.where(numbers.between(low, high))
        nulled[column] = int(numbers.isna().sum())
        df[column] = numbers
    return df, nulled


def convert_timestamps(df):
    """Turn timestamp text into real datetimes in UTC."""
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df["received_at"] = pd.to_datetime(df["received_at"], utc=True)
    return df


def add_derived_columns(df):
    """Add columns calculated from existing ones."""
    df["latency_seconds"] = (df["received_at"] - df["timestamp"]).dt.total_seconds().round(1)
    df["is_late"] = df["latency_seconds"] > MAX_LATENCY_MINUTES * 60
    return df


def clean(df):
    """Run every cleaning step in order and return the result plus a summary."""
    rows_in = len(df)
    df, duplicates_removed = remove_duplicates(df)
    df = standardize_text(df)
    df, nulled = convert_numbers(df)
    df = convert_timestamps(df)
    df = add_derived_columns(df)
    df = df.sort_values(["satellite_id", "timestamp"]).reset_index(drop=True)

    summary = {
        "rows_in": rows_in,
        "duplicates_removed": duplicates_removed,
        "rows_out": len(df),
        "values_nulled": {k: v for k, v in nulled.items() if v > 0},
        "late_records": int(df["is_late"].sum()),
    }
    return df, summary


if __name__ == "__main__":
    raw = load_raw(RAW_PATH)
    processed, summary = clean(raw)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    processed.to_csv(OUT_PATH, index=False)

    print(f"Wrote {len(processed)} rows to {OUT_PATH}\n")
    for key, value in summary.items():
        print(f"{key}: {value}")

    check = summary["rows_in"] - summary["duplicates_removed"] == summary["rows_out"]
    print(f"\nReconciliation (rows_in - duplicates_removed == rows_out): {check}")
    print("\nColumn types:")
    print(processed.dtypes)