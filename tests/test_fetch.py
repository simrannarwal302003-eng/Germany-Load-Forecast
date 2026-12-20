from datetime import UTC, datetime

from fetch import parse_series


def test_parse_series_skips_empty_hours():
    data = {"series": [[1704067200000, 45000.5], [1704070800000, None]]}
    rows = parse_series(data)
    assert rows == [(datetime(2024, 1, 1, tzinfo=UTC), 45000.5)]
