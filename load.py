"""Download new SMARD data and store it in PostgreSQL."""
from datetime import UTC, datetime

from db import connect
from fetch import SERIES, get_range

FIRST_DAY = datetime(2023, 1, 1, tzinfo=UTC)


def latest_time(conn, series):
    """Newest hour already stored for this series, or None if there is none."""
    row = conn.execute("SELECT max(ts) FROM readings WHERE series = %s", (series,)).fetchone()
    return row[0]


def save_rows(conn, series, rows):
    """Insert rows. Hours that are already stored are skipped, so this is safe to rerun."""
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO readings (series, ts, value_mwh) VALUES (%s, %s, %s) "
            "ON CONFLICT (series, ts) DO NOTHING",
            [(series, time, value) for time, value in rows],
        )
    conn.commit()


def main():
    now = datetime.now(UTC)
    with connect() as conn:
        for name, series_id in SERIES.items():
            start = latest_time(conn, name) or FIRST_DAY
            rows = get_range(series_id, start, now)
            save_rows(conn, name, rows)
            print(f"{name}: {len(rows)} hours downloaded")


if __name__ == "__main__":
    main()
