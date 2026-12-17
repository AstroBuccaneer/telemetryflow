from alerts import detect_alerts
from clean import clean
from helpers import raw_df, raw_row


def alerts_for(*rows):
    processed, _ = clean(raw_df(*rows))
    return detect_alerts(processed)


def test_healthy_fleet_has_no_alerts():
    alerts = alerts_for(raw_row(minute=0), raw_row(minute=1))
    assert alerts.empty


def test_low_battery_is_one_grouped_critical_alert():
    alerts = alerts_for(
        raw_row(minute=0, satellite_id="SAT-002", battery_voltage="24.0"),
        raw_row(minute=1, satellite_id="SAT-002", battery_voltage="22.5"),
        raw_row(minute=2, satellite_id="SAT-002", battery_voltage="22.0"),
    )
    assert len(alerts) == 1
    alert = alerts.iloc[0]
    assert alert["alert_type"] == "LOW_BATTERY"
    assert alert["severity"] == "critical"
    assert alert["reading_count"] == 3
    assert alert["worst_value"] == 22.0


def test_slightly_low_battery_is_only_a_warning():
    alerts = alerts_for(raw_row(battery_voltage="24.5"))
    assert list(alerts["severity"]) == ["warning"]


def test_silent_satellite_is_detected():
    rows = [raw_row(minute=m, satellite_id="SAT-001") for m in range(11)]
    rows += [raw_row(minute=m, satellite_id="SAT-003") for m in range(3)]
    alerts = alerts_for(*rows)
    assert list(alerts["alert_type"]) == ["SATELLITE_SILENT"]
    assert alerts.iloc[0]["satellite_id"] == "SAT-003"
    assert alerts.iloc[0]["worst_value"] == 8.0