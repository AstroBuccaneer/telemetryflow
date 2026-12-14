import random
from pathlib import Path
import pandas as pd
from generate_telemetry import generate


def minutes_since_start(df):
    """How many minutes after the first reading each row happened."""
    ts = pd.to_datetime(df["timestamp"])
    return (ts - ts.min()).dt.total_seconds() / 60


def drain_battery(df, satellite_id="SAT-002", start_minute=40, volts_per_minute=0.3):
    """Scenario 3: one satellite's battery steadily drops."""
    minutes = minutes_since_start(df)
    mask = (df["satellite_id"] == satellite_id) & (minutes >= start_minute)
    drop = (minutes[mask] - start_minute) * volts_per_minute
    df.loc[mask, "battery_voltage"] = (df.loc[mask, "battery_voltage"] - drop).round(2)
    return df


def silence_satellite(df, satellite_id="SAT-003", after_minute=45):
    """Scenario 4: a satellite stops sending telemetry."""
    minutes = minutes_since_start(df)
    keep = ~((df["satellite_id"] == satellite_id) & (minutes >= after_minute))
    return df[keep].reset_index(drop=True)


def add_received_at(df, rng, late_start=30, late_end=35, late_minutes=20):
    """Scenario 5: normal 1-5 second delay; one batch arrives 20 minutes late."""
    ts = pd.to_datetime(df["timestamp"])
    delays = pd.to_timedelta([rng.uniform(1, 5) for _ in range(len(df))], unit="s")
    received = ts + delays
    minutes = minutes_since_start(df)
    late = (minutes >= late_start) & (minutes < late_end)
    received[late] = received[late] + pd.Timedelta(minutes=late_minutes)
    df["received_at"] = received.map(lambda t: t.isoformat(timespec="seconds"))
    return df


def corrupt_temperatures(df, rng, count=3):
    """Scenario 2: some temperature readings arrive as text."""
    df["temperature_c"] = df["temperature_c"].astype(object)
    for index in rng.sample(range(len(df)), count):
        df.at[index, "temperature_c"] = rng.choice(["ERR", "N/A", "sensor_fault"])
    return df


def add_duplicates(df, rng, count=5):
    """Scenario 1: some records arrive twice."""
    dupes = df.loc[rng.sample(range(len(df)), count)]
    df = pd.concat([df, dupes], ignore_index=True)
    return df.sort_values(["timestamp", "satellite_id"]).reset_index(drop=True)


if __name__ == "__main__":
    rng = random.Random(99)
    df = generate()
    df = drain_battery(df)
    df = silence_satellite(df)
    df = add_received_at(df, rng)
    df = corrupt_temperatures(df, rng)
    df = add_duplicates(df, rng)

    out_path = Path("data/raw/telemetry_messy.csv")
    df.to_csv(out_path, index=False)

    print(f"Wrote {len(df)} rows to {out_path}")
    print("Rows per satellite:\n", df["satellite_id"].value_counts().sort_index())
    print("Duplicate rows:", df.duplicated().sum())
    numeric_temp = pd.to_numeric(df["temperature_c"], errors="coerce")
    print("Bad temperatures:\n", df.loc[numeric_temp.isna(), ["satellite_id", "timestamp", "temperature_c"]])
    print("Lowest battery per satellite:\n", df.groupby("satellite_id")["battery_voltage"].min())