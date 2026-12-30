# Germany electricity demand forecast

## Problem
Electricity has to be produced at the same moment it is used. Grid operators and
energy traders plan power plants a day ahead, so a good forecast of tomorrow's
hourly demand saves money and keeps the grid stable.

## Data
Hourly electricity data from SMARD: Bundesnetzagentur | SMARD.de (CC BY 4.0).

## Goals
- Download hourly consumption, solar and wind data for Germany and store it in PostgreSQL
- Build calendar and weather-free features (hour, weekday, holidays)
- Compare a simple baseline with linear regression and gradient boosting
- Forecast the next 24 hours and show it in a small dashboard
- Run everything with Docker and test it with GitHub Actions

## Results
Test period: the newest 90 days (2,160 hours). Training: about 32,700 hours from January 2023 onwards.

| Model | MAE (MWh) | MAPE |
|---|---|---|
| Baseline: same hour last week | 3,046 | 5.53% |
| Linear regression | 2,490 | 4.46% |
| Gradient boosting | 1,593 | 2.82% |

Gradient boosting wins: its average error is about 48% lower than the baseline.
With only one year of history it did not beat the baseline, because the test
months had hardly been seen in training. Going back to 2023 fixed that.

Patterns in the data:
- Demand is lowest at 2-3 am and highest late morning, with a second peak around 6 pm (German time).
- Weekends are clearly lower than weekdays, Sundays most of all, and public holidays are about 16% lower than normal days.
- Winter demand is about 23% higher than summer demand.

Biggest errors: the five worst test days were 24 Dec 2026 (mean error 7,200 MWh), 28 Dec 2026 (5,500 MWh), 28 Nov 2026 (3,500 MWh), 7 Dec 2026 (3,300 MWh) and 21 Dec 2026 (3,200 MWh); none was a public holiday, but two (24 and 28 Dec) fall between Christmas Eve and New Year.

Limitations: only nationwide holidays are used (Bavaria and other states have more),
and there is no weather data yet.
