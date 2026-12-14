import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
import pandas as pd

SATELLITES = ["SAT-001", "SAT-002", "SAT-003"]

def make_reading(satellite_id, timestamp):
    """Return one telemetry record as a dictionary."""
    return {
        "satellite_id": satellite_id,
        "timestamp": timestamp.isoformat(),
        "battery_voltage": round(random.gauss(28.0, 0.5), 2),
        "solar_output_w": round(random.gauss(1200, 50), 1),
        "temperature_c": round(random.gauss(20, 3), 1),
        "signal_strength_dbm": round(random.gauss(-90, 4), 1),
        "altitude_km": round(random.gauss(550, 0.5), 2),
        "status": "NOMINAL",
    }

def generate(minutes=60, interval_seconds=60, seed=42):
    """One reading per satellite per interval."""
    random.seed(seed)
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    rows = []
    for offset in range(0, minutes * 60, interval_seconds):
        timestamp = start + timedelta(seconds=offset)
        for satellite_id in SATELLITES:
            rows.append(make_reading(satellite_id, timestamp))
    return pd.DataFrame(rows)

if __name__ == "__main__":
    df = generate()
    out_path = Path("data/raw/telemetry_day1.csv")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    print(f"Wrote {len(df)} rows to {out_path}")
    print(df.head())