"""Turn stored readings into a table the model can learn from."""
import holidays
import pandas as pd


def load_series(conn, series="load"):
    rows = conn.execute(
        "SELECT ts, value_mwh FROM readings WHERE series = %s ORDER BY ts", (series,)
    ).fetchall()
    table = pd.DataFrame(rows, columns=["ts", "load"])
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
    return out
