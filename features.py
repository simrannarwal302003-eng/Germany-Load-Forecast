"""Turn stored readings into a table the model can learn from."""
import pandas as pd


def load_series(conn, series="load"):
    rows = conn.execute(
        "SELECT ts, value_mwh FROM readings WHERE series = %s ORDER BY ts", (series,)
    ).fetchall()
    table = pd.DataFrame(rows, columns=["ts", "load"])
    table["ts"] = pd.to_datetime(table["ts"], utc=True)
    return table.set_index("ts")
