"""Compare a simple baseline with two models and save the best one."""
from pathlib import Path

import joblib
import pandas as pd
import psycopg
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error

from db import connect
from features import FEATURES, add_features, load_csv, load_series

TEST_DAYS = 90


def split_by_time(table, test_days=TEST_DAYS):
    """Train on older data, test on the newest days. Never split time series randomly."""
    cutoff = table.index.max() - pd.Timedelta(days=test_days)
    return table[table.index <= cutoff], table[table.index > cutoff]


def score(actual, predicted):
    return {
        "MAE (MWh)": round(mean_absolute_error(actual, predicted)),
        "MAPE (%)": round(100 * mean_absolute_percentage_error(actual, predicted), 2),
    }


def get_table():
    """Load from PostgreSQL, or from data/load.csv if the database is not running."""
    try:
        with connect() as conn:
            return load_series(conn)
    except (psycopg.OperationalError, KeyError):
        print("Database not available, reading data/load.csv")
        return load_csv()


def evaluate(table):
    train, test = split_by_time(table.dropna())
    print(f"train: {len(train)} hours, test: {len(test)} hours")
    results = {"baseline: last week": score(test["load"], test["lag_168h"])}
    models = {
        "linear regression": LinearRegression(),
        "gradient boosting": HistGradientBoostingRegressor(random_state=42),
    }
    for name, model in models.items():
        model.fit(train[FEATURES], train["load"])
        results[name] = score(test["load"], model.predict(test[FEATURES]))
    return pd.DataFrame(results).T, models


def main():
    table = add_features(get_table())
    results, models = evaluate(table)
    print(results)
    best = results["MAE (MWh)"].drop("baseline: last week").idxmin()
    model = models[best]
    data = table.dropna()
    model.fit(data[FEATURES], data["load"])  # retrain on all data
    Path("models").mkdir(exist_ok=True)
    joblib.dump({"name": best, "model": model}, "models/model.joblib")
    print(f"Saved {best} to models/model.joblib")


if __name__ == "__main__":
    main()
