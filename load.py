"""Download SMARD data and store it in PostgreSQL."""
from datetime import datetime, timezone

from db import connect
from fetch import SERIES, get_range

FIRST_DAY = datetime(2023, 1, 1, tzinfo=timezone.utc)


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
    now = datetime.now(timezone.utc)
    with connect() as conn:
        rows = get_range(SERIES["load"], FIRST_DAY, now)
        save_rows(conn, "load", rows)
        print(f"load: {len(rows)} hours downloaded")


if __name__ == "__main__":
    main()
