"""Predict the next 24 hours and store the forecast."""
from pathlib import Path

import joblib
import pandas as pd
import psycopg

from db import connect
from features import FEATURES, add_features
from train import get_table


def next_24_hours(history):
    """Add 24 empty future hours to the table and build their features."""
    last = history.index.max()
    future = pd.date_range(last + pd.Timedelta(hours=1), periods=24, freq="h")
    extended = pd.concat([history, pd.DataFrame(index=future, columns=["load"], dtype=float)])
    return add_features(extended).loc[future]


def save_forecast(name, predicted):
    """Store the forecast in PostgreSQL, or in data/forecast.csv if the database is not running."""
    try:
        with connect() as conn, conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO forecasts (model, ts, predicted_mwh) VALUES (%s, %s, %s) "
                "ON CONFLICT (model, ts) DO UPDATE SET predicted_mwh = EXCLUDED.predicted_mwh, "
                "created_at = now()",
                [(name, ts, float(value)) for ts, value in predicted.items()],
            )
        print("Saved forecast to the database")
    except (psycopg.OperationalError, KeyError):
        Path("data").mkdir(exist_ok=True)
        predicted.rename("predicted_mwh").to_csv("data/forecast.csv", index_label="ts")
        print("Database not available, saved forecast to data/forecast.csv")


def main():
    saved = joblib.load("models/model.joblib")
    future = next_24_hours(get_table())
    predicted = pd.Series(saved["model"].predict(future[FEATURES]), index=future.index)
    save_forecast(saved["name"], predicted)
    print(predicted.round())


if __name__ == "__main__":
    main()
