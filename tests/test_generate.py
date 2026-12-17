from generate_telemetry import generate


def test_row_count_is_timestamps_times_satellites():
    df = generate(minutes=10)
    assert len(df) == 10 * 3


def test_same_seed_gives_same_data():
    assert generate(seed=42).equals(generate(seed=42))


def test_different_seed_gives_different_values():
    assert not generate(seed=42).equals(generate(seed=7))