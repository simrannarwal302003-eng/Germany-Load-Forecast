CREATE TABLE IF NOT EXISTS readings (
    series    TEXT             NOT NULL,  -- 'load', 'solar' or 'wind_onshore'
    ts        TIMESTAMPTZ      NOT NULL,  -- start of the hour
    value_mwh DOUBLE PRECISION NOT NULL,  -- energy in that hour
    PRIMARY KEY (series, ts)
);

CREATE TABLE IF NOT EXISTS forecasts (
    model         TEXT             NOT NULL,
    ts            TIMESTAMPTZ      NOT NULL,
    predicted_mwh DOUBLE PRECISION NOT NULL,
    created_at    TIMESTAMPTZ      NOT NULL DEFAULT now(),
    PRIMARY KEY (model, ts)
);
