import pandas as pd

# Alert thresholds: the values that mean "a satellite needs attention".
BATTERY_WARNING_V = 25.0
BATTERY_CRITICAL_V = 23.0
TEMP_HIGH_C = 45.0
TEMP_LOW_C = -10.0
SIGNAL_WEAK_DBM = -105.0
SILENCE_MINUTES = 5


def summarize(df, mask, alert_type, value_column, threshold, worst, severity_fn, message_fn):
    """Group readings that broke a rule into ONE alert per satellite."""
    hits = df[mask]
    alerts = []
    for satellite_id, group in hits.groupby("satellite_id"):
        worst_value = group[value_column].min() if worst == "min" else group[value_column].max()
        alerts.append({
            "satellite_id": satellite_id,
            "alert_type": alert_type,
            "severity": severity_fn(worst_value),
            "first_seen_at": group["timestamp"].min(),
            "last_seen_at": group["timestamp"].max(),
            "reading_count": len(group),
            "worst_value": round(float(worst_value), 2),
            "threshold": threshold,
            "message": message_fn(satellite_id, worst_value, len(group)),
        })
    return alerts


def low_battery(df):
    return summarize(
        df, df["battery_voltage"] < BATTERY_WARNING_V, "LOW_BATTERY", "battery_voltage",
        BATTERY_WARNING_V, "min",
        lambda v: "critical" if v < BATTERY_CRITICAL_V else "warning",
        lambda s, v, n: f"{s} battery fell to {v:.2f} V ({n} readings below {BATTERY_WARNING_V} V)",
    )


def temperature(df):
    hot = summarize(
        df, df["temperature_c"] > TEMP_HIGH_C, "HIGH_TEMPERATURE", "temperature_c",
        TEMP_HIGH_C, "max", lambda v: "critical",
        lambda s, v, n: f"{s} temperature reached {v:.1f} C",
    )
    cold = summarize(
        df, df["temperature_c"] < TEMP_LOW_C, "LOW_TEMPERATURE", "temperature_c",
        TEMP_LOW_C, "min", lambda v: "critical",
        lambda s, v, n: f"{s} temperature dropped to {v:.1f} C",
    )
    return hot + cold


def weak_signal(df):
    return summarize(
        df, df["signal_strength_dbm"] < SIGNAL_WEAK_DBM, "WEAK_SIGNAL", "signal_strength_dbm",
        SIGNAL_WEAK_DBM, "min", lambda v: "warning",
        lambda s, v, n: f"{s} signal dropped to {v:.1f} dBm",
    )


def late_data(df):
    late = df.assign(latency_minutes=df["latency_seconds"] / 60)
    return summarize(
        late, late["is_late"], "LATE_DATA", "latency_minutes",
        SILENCE_MINUTES, "max", lambda v: "warning",
        lambda s, v, n: f"{s} had {n} readings arrive late (up to {v:.1f} minutes)",
    )


def silent_satellites(df):
    """A satellite is silent if its last reading is well behind the rest of the fleet."""
    fleet_latest = df["timestamp"].max()
    alerts = []
    for satellite_id, group in df.groupby("satellite_id"):
        last_seen = group["timestamp"].max()
        gap_minutes = (fleet_latest - last_seen).total_seconds() / 60
        if gap_minutes > SILENCE_MINUTES:
            alerts.append({
                "satellite_id": satellite_id,
                "alert_type": "SATELLITE_SILENT",
                "severity": "critical",
                "first_seen_at": last_seen,
                "last_seen_at": fleet_latest,
                "reading_count": 0,
                "worst_value": round(gap_minutes, 2),
                "threshold": SILENCE_MINUTES,
                "message": f"{satellite_id} has sent nothing for {gap_minutes:.0f} minutes",
            })
    return alerts


def detect_alerts(processed_df):
    """Run every alert rule on the cleaned data and return one table of alerts."""
    alerts = (
        low_battery(processed_df)
        + temperature(processed_df)
        + weak_signal(processed_df)
        + late_data(processed_df)
        + silent_satellites(processed_df)
    )
    return pd.DataFrame(alerts)


if __name__ == "__main__":
    from clean import clean
    from validate import RAW_PATH, load_raw

    processed, _ = clean(load_raw(RAW_PATH))
    alerts = detect_alerts(processed)
    print(f"{len(alerts)} alerts\n")
    print(alerts[["satellite_id", "alert_type", "severity", "message"]].to_string(index=False))