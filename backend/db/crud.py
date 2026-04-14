from sqlalchemy import text
from backend.db.database import SessionLocal
from datetime import datetime, timedelta
import logging

log = logging.getLogger(__name__)


def get_recent_weather(city: str, hours: int = 24) -> list[dict]:
    since = datetime.utcnow() - timedelta(hours=hours)
    with SessionLocal() as db:
        rows = db.execute(
            text("""
                SELECT city, timestamp, temperature, humidity, pressure,
                       wind_speed, rainfall, hour, day_of_week, month,
                       is_weekend, hour_sin, hour_cos, month_sin, month_cos,
                       temp_lag_1h, temp_lag_3h, temp_lag_6h, temp_lag_12h, temp_lag_24h,
                       rain_lag_1h, rain_lag_6h,
                       temp_rolling_mean_6h, temp_rolling_std_6h,
                       temp_rolling_mean_24h, rain_rolling_sum_24h, wind_rolling_max_6h
                FROM weather_processed
                WHERE city = :city AND timestamp >= :since
                ORDER BY timestamp ASC
                LIMIT :limit
            """),
            {"city": city, "since": since, "limit": hours},
        ).fetchall()
    return [dict(r._mapping) for r in rows]


def get_weather_history(city: str, days: int = 30, limit: int = 720) -> list[dict]:
    since = datetime.utcnow() - timedelta(days=days)
    with SessionLocal() as db:
        rows = db.execute(
            text("""
                SELECT city, timestamp, temperature, humidity, pressure,
                       wind_speed, rainfall, weather_main
                FROM weather_raw
                WHERE city = :city AND timestamp >= :since
                ORDER BY timestamp DESC
                LIMIT :limit
            """),
            {"city": city, "since": since, "limit": limit},
        ).fetchall()
    return [dict(r._mapping) for r in rows]


def get_active_alerts(city: str) -> list[dict]:
    with SessionLocal() as db:
        rows = db.execute(
            text("""
                SELECT id, city, alert_type, label, value, active, created_at
                FROM weather_alerts
                WHERE city = :city AND active = TRUE
                ORDER BY created_at DESC
                LIMIT 20
            """),
            {"city": city},
        ).fetchall()
    return [dict(r._mapping) for r in rows]


def get_latest_weather_row(city: str) -> dict | None:
    with SessionLocal() as db:
        row = db.execute(
            text("""
                SELECT temperature, rainfall, wind_speed, humidity, timestamp
                FROM weather_processed
                WHERE city = :city
                ORDER BY timestamp DESC
                LIMIT 1
            """),
            {"city": city},
        ).fetchone()
    return dict(row._mapping) if row else None


def create_alert(city: str, alert_type: str, label: str, value: float):
    with SessionLocal() as db:
        db.execute(
            text("""
                INSERT INTO weather_alerts (city, alert_type, label, value, active)
                VALUES (:city, :type, :label, :value, TRUE)
            """),
            {"city": city, "type": alert_type, "label": label, "value": value},
        )
        db.commit()
