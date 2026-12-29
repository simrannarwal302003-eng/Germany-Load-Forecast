"""Download hourly electricity data from SMARD (Bundesnetzagentur | SMARD.de)."""
from datetime import UTC, datetime

import requests

BASE_URL = "https://www.smard.de/app/chart_data"

# SMARD's number for each data series we use
SERIES = {
    "load": 410,  # total electricity consumption (Netzlast)
    "solar": 4068,  # solar generation
    "wind_onshore": 4067,  # onshore wind generation
}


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
        time = datetime.fromtimestamp(timestamp_ms / 1000, tz=UTC)
        rows.append((time, value))
    return rows


def get_week(series_id, week_start, region="DE"):
    """Download one week of hourly values."""
    url = f"{BASE_URL}/{series_id}/{region}/{series_id}_{region}_hour_{week_start}.json"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return parse_series(response.json())


def get_range(series_id, start, end, region="DE"):
    """Download all hourly values between two datetimes."""
    start_ms = start.timestamp() * 1000
    end_ms = end.timestamp() * 1000
    one_week_ms = 7 * 24 * 60 * 60 * 1000
    rows = []
    for week_start in get_week_starts(series_id, region):
        if week_start + one_week_ms < start_ms or week_start > end_ms:
            continue
        for time, value in get_week(series_id, week_start, region):
            if start <= time <= end:
                rows.append((time, value))
    return rows


if __name__ == "__main__":
    from pathlib import Path

    import pandas as pd

    end = datetime.now(UTC)
    start = datetime(2023, 1, 1, tzinfo=UTC)  # several years, so every season is seen more than once
    rows = get_range(SERIES["load"], start, end)
    table = pd.DataFrame(rows, columns=["time", "load_mwh"])
    Path("data").mkdir(exist_ok=True)
    table.to_csv("data/load.csv", index=False)
    print(table.head())
    print(f"Saved {len(table)} hours to data/load.csv")
