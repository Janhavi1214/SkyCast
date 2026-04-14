-- SkyCast Database Initialisation
-- This runs automatically when the PostgreSQL container starts for the first time.

CREATE TABLE IF NOT EXISTS weather_raw (
    id           SERIAL PRIMARY KEY,
    city         VARCHAR(100) NOT NULL,
    timestamp    TIMESTAMP NOT NULL,
    temperature  FLOAT,
    feels_like   FLOAT,
    humidity     FLOAT,
    pressure     FLOAT,
    wind_speed   FLOAT,
    rainfall     FLOAT DEFAULT 0.0,
    clouds_pct   FLOAT,
    weather_main VARCHAR(50),
    visibility   FLOAT,
    latitude     FLOAT,
    longitude    FLOAT,
    created_at   TIMESTAMP DEFAULT NOW(),
    UNIQUE (city, timestamp)
);

CREATE INDEX IF NOT EXISTS idx_raw_city_ts ON weather_raw (city, timestamp);

CREATE TABLE IF NOT EXISTS weather_processed (
    id                     SERIAL PRIMARY KEY,
    city                   VARCHAR(100) NOT NULL,
    timestamp              TIMESTAMP NOT NULL,
    temperature            FLOAT,
    humidity               FLOAT,
    pressure               FLOAT,
    wind_speed             FLOAT,
    rainfall               FLOAT DEFAULT 0.0,
    hour                   INT,
    day_of_week            INT,
    month                  INT,
    is_weekend             INT,
    hour_sin               FLOAT,
    hour_cos               FLOAT,
    month_sin              FLOAT,
    month_cos              FLOAT,
    temp_lag_1h            FLOAT,
    temp_lag_3h            FLOAT,
    temp_lag_6h            FLOAT,
    temp_lag_12h           FLOAT,
    temp_lag_24h           FLOAT,
    rain_lag_1h            FLOAT,
    rain_lag_6h            FLOAT,
    temp_rolling_mean_6h   FLOAT,
    temp_rolling_std_6h    FLOAT,
    temp_rolling_mean_24h  FLOAT,
    rain_rolling_sum_24h   FLOAT,
    wind_rolling_max_6h    FLOAT,
    created_at             TIMESTAMP DEFAULT NOW(),
    UNIQUE (city, timestamp)
);

CREATE INDEX IF NOT EXISTS idx_proc_city_ts ON weather_processed (city, timestamp);

CREATE TABLE IF NOT EXISTS weather_alerts (
    id          SERIAL PRIMARY KEY,
    city        VARCHAR(100) NOT NULL,
    alert_type  VARCHAR(50),
    label       VARCHAR(200),
    value       FLOAT,
    active      BOOLEAN DEFAULT TRUE,
    created_at  TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_alerts_city ON weather_alerts (city, active);
