from clean import clean
from helpers import raw_df, raw_row


def test_duplicates_removed_and_rows_reconcile():
    row = raw_row(minute=0)
    processed, summary = clean(raw_df(row, row, raw_row(minute=1)))
    assert summary["duplicates_removed"] == 1
    assert summary["rows_in"] - summary["duplicates_removed"] == summary["rows_out"] == 2


def test_bad_value_becomes_null_but_row_is_kept():
    processed, _ = clean(raw_df(raw_row(temperature_c="sensor_fault")))
    assert len(processed) == 1
    assert processed["temperature_c"].isna().iloc[0]
    assert processed["battery_voltage"].iloc[0] == 28.0


def test_late_record_is_flagged_not_removed():
    processed, summary = clean(raw_df(raw_row(delay_seconds=20 * 60)))
    assert len(processed) == 1
    assert bool(processed["is_late"].iloc[0])
    assert summary["late_records"] == 1


def test_cleaning_is_idempotent():
    df = raw_df(raw_row(minute=0), raw_row(minute=0), raw_row(minute=1, temperature_c="ERR"))
    first, _ = clean(df.copy())
    second, _ = clean(df.copy())
    assert first.equals(second)