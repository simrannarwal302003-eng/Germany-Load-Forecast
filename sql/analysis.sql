-- 1. Average demand for each hour of the day (German time)
SELECT extract(hour FROM ts AT TIME ZONE 'Europe/Berlin') AS hour,
       round(avg(value_mwh)) AS avg_mwh
FROM readings
WHERE series = 'load'
GROUP BY hour
ORDER BY hour;

-- 2. Average demand for each weekday (0 = Sunday, 6 = Saturday)
SELECT extract(dow FROM ts AT TIME ZONE 'Europe/Berlin') AS weekday,
       round(avg(value_mwh)) AS avg_mwh
FROM readings
WHERE series = 'load'
GROUP BY weekday
ORDER BY weekday;

-- 3. Total demand per month, in GWh
SELECT date_trunc('month', ts AT TIME ZONE 'Europe/Berlin') AS month,
       round(sum(value_mwh) / 1000) AS total_gwh
FROM readings
WHERE series = 'load'
GROUP BY month
ORDER BY month;
