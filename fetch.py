"""Download hourly electricity data from SMARD (Bundesnetzagentur | SMARD.de)."""
from datetime import datetime, timezone

import requests

BASE_URL = "https://www.smard.de/app/chart_data"


def get_week_starts(series_id, region="DE"):
    """Return the start time (in milliseconds) of every week SMARD has data for."""
    url = f"{BASE_URL}/{series_id}/{region}/index_hour.json"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()["timestamps"]


def parse_series(data):
    """Turn SMARD's JSON into a list of (time, value) pairs and skip empty hours."""
    rows = []
    for timestamp_ms, value in data["series"]:
        if value is None:
            continue
        time = datetime.fromtimestamp(timestamp_ms / 1000, tz=timezone.utc)
        rows.append((time, value))
    return rows


def get_week(series_id, week_start, region="DE"):
    """Download one week of hourly values."""
    url = f"{BASE_URL}/{series_id}/{region}/{series_id}_{region}_hour_{week_start}.json"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return parse_series(response.json())


if __name__ == "__main__":
    weeks = get_week_starts(410)
    rows = get_week(410, weeks[-2])
    for time, value in rows[:5]:
        print(time, value)
    print(f"{len(rows)} hours")
