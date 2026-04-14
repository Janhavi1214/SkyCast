from sqlalchemy import Column, Integer, Float, String, Boolean, DateTime, UniqueConstraint
from sqlalchemy.sql import func
from backend.db.database import Base


class WeatherRaw(Base):
    __tablename__ = "weather_raw"
    __table_args__ = (UniqueConstraint("city", "timestamp"),)

    id          = Column(Integer, primary_key=True, index=True)
    city        = Column(String(100), nullable=False, index=True)
    timestamp   = Column(DateTime, nullable=False, index=True)
    temperature = Column(Float)
    feels_like  = Column(Float)
    humidity    = Column(Float)
    pressure    = Column(Float)
    wind_speed  = Column(Float)
    rainfall    = Column(Float, default=0.0)
    clouds_pct  = Column(Float)
    weather_main= Column(String(50))
    visibility  = Column(Float)
    latitude    = Column(Float)
    longitude   = Column(Float)
    created_at  = Column(DateTime, server_default=func.now())


class WeatherProcessed(Base):
    __tablename__ = "weather_processed"
    __table_args__ = (UniqueConstraint("city", "timestamp"),)

    id                     = Column(Integer, primary_key=True, index=True)
    city                   = Column(String(100), nullable=False, index=True)
    timestamp              = Column(DateTime, nullable=False, index=True)
    temperature            = Column(Float)
    humidity               = Column(Float)
    pressure               = Column(Float)
    wind_speed             = Column(Float)
    rainfall               = Column(Float, default=0.0)
    hour                   = Column(Integer)
    day_of_week            = Column(Integer)
    month                  = Column(Integer)
    is_weekend             = Column(Integer)
    hour_sin               = Column(Float)
    hour_cos               = Column(Float)
    month_sin              = Column(Float)
    month_cos              = Column(Float)
    temp_lag_1h            = Column(Float)
    temp_lag_3h            = Column(Float)
    temp_lag_6h            = Column(Float)
    temp_lag_12h           = Column(Float)
    temp_lag_24h           = Column(Float)
    rain_lag_1h            = Column(Float)
    rain_lag_6h            = Column(Float)
    temp_rolling_mean_6h   = Column(Float)
    temp_rolling_std_6h    = Column(Float)
    temp_rolling_mean_24h  = Column(Float)
    rain_rolling_sum_24h   = Column(Float)
    wind_rolling_max_6h    = Column(Float)
    created_at             = Column(DateTime, server_default=func.now())


class WeatherAlert(Base):
    __tablename__ = "weather_alerts"

    id         = Column(Integer, primary_key=True, index=True)
    city       = Column(String(100), nullable=False, index=True)
    alert_type = Column(String(50))
    label      = Column(String(200))
    value      = Column(Float)
    active     = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
