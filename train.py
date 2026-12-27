"""Compare a simple baseline with models."""
import pandas as pd
import psycopg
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


def main():
    table = add_features(get_table()).dropna()
    train, test = split_by_time(table)
    print(f"train: {len(train)} hours, test: {len(test)} hours")
    print("baseline: last week", score(test["load"], test["lag_168h"]))

    model = LinearRegression()
    model.fit(train[FEATURES], train["load"])
    print("linear regression", score(test["load"], model.predict(test[FEATURES])))


if __name__ == "__main__":
    main()
