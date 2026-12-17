from datetime import datetime, timedelta, timezone

import pandas as pd

START = datetime(2026, 1, 1, tzinfo=timezone.utc)


def raw_row(minute=0, satellite_id="SAT-001", delay_seconds=3, **overrides):
    """One healthy raw record (all text, like load_raw returns). Override any field."""
    measured = START + timedelta(minutes=minute)
    received = measured + timedelta(seconds=delay_seconds)
    row = {
        "satellite_id": satellite_id,
        "timestamp": measured.isoformat(),
        "battery_voltage": "28.0",
        "solar_output_w": "1200.0",
        "temperature_c": "20.0",
        "signal_strength_dbm": "-90.0",
        "altitude_km": "550.0",
        "status": "NOMINAL",
        "received_at": received.isoformat(),
    }
    row.update(overrides)
    return row


def raw_df(*rows):
    """Build a raw DataFrame from raw_row(...) dictionaries."""
    return pd.DataFrame(list(rows))