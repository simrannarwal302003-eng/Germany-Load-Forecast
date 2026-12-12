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
