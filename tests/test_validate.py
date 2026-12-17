from helpers import raw_df, raw_row
from validate import validate


def checks_found(df):
    return list(validate(df)["check_name"])


def test_healthy_data_has_no_issues():
    df = raw_df(raw_row(minute=0), raw_row(minute=1))
    assert checks_found(df) == []


def test_text_in_number_field_is_invalid_type():
    df = raw_df(raw_row(temperature_c="ERR"))
    assert checks_found(df) == ["invalid_type"]


def test_impossible_value_is_out_of_range():
    df = raw_df(raw_row(battery_voltage="99"))
    assert checks_found(df) == ["out_of_range"]


def test_blank_field_is_missing_value():
    df = raw_df(raw_row(status=""))
    assert checks_found(df) == ["missing_value"]


def test_duplicate_flags_only_the_copy():
    row = raw_row(minute=0)
    issues = validate(raw_df(row, row))
    assert list(issues["check_name"]) == ["duplicate_record"]
    assert list(issues["row_number"]) == [1]


def test_late_arrival_over_five_minutes():
    df = raw_df(raw_row(delay_seconds=6 * 60))
    assert checks_found(df) == ["late_arrival"]