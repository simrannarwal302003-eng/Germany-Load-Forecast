"""Turn stored readings into a table the model can learn from."""
import holidays
import pandas as pd

FEATURES = ["hour", "weekday", "month", "holiday", "lag_24h", "lag_168h"]


def load_series(conn, series="load"):
    rows = conn.execute(
        "SELECT ts, value_mwh FROM readings WHERE series = %s ORDER BY ts", (series,)
    ).fetchall()
    table = pd.DataFrame(rows, columns=["ts", "load"])
    table["ts"] = pd.to_datetime(table["ts"], utc=True)
    return table.set_index("ts")


def load_csv(path="data/load.csv"):
    """Read the CSV written by fetch.py, for when the database is not running."""
    table = pd.read_csv(path).rename(columns={"time": "ts", "load_mwh": "load"})
    table["ts"] = pd.to_datetime(table["ts"], utc=True)
    return table.set_index("ts")


def add_features(table):
    """Add calendar columns. Expects one row per hour, indexed by UTC time."""
    out = table.asfreq("h")  # makes missing hours visible as empty rows
    local = out.index.tz_convert("Europe/Berlin")
    years = range(local.year.min(), local.year.max() + 1)
    de_holidays = holidays.Germany(years=years)
    out["hour"] = local.hour
    out["weekday"] = local.day_of_week
    out["month"] = local.month
    out["holiday"] = [int(day in de_holidays) for day in local.date]
    out["lag_24h"] = out["load"].shift(24)  # same hour yesterday
    out["lag_168h"] = out["load"].shift(168)  # same hour last week
    return out
