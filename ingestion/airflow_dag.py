"""
SkyCast — Apache Airflow DAG
Hourly batch ingestion of historical weather data from Open-Meteo API.
No API key required. Covers last 5 days of hourly observations.
"""

from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import requests
import psycopg2
import os
import logging

log = logging.getLogger(__name__)

default_args = {
    "owner": "skycast",
    "depends_on_past": False,
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
    "email_on_failure": False,
}

CITIES = {
    "Mumbai":    (19.0760,  72.8777),
    "Delhi":     (28.6139,  77.2090),
    "London":    (51.5074,  -0.1278),
    "New York":  (40.7128, -74.0060),
    "Tokyo":     (35.6762, 139.6503),
    "Sydney":    (-33.8688, 151.2093),
}


def fetch_and_store_historical(**context):
    conn = psycopg2.connect(os.getenv("POSTGRES_URL"))
    cur = conn.cursor()
    inserted = 0

    for city, (lat, lon) in CITIES.items():
        url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            f"&hourly=temperature_2m,precipitation,windspeed_10m,"
            f"relativehumidity_2m,pressure_msl,cloudcover,visibility"
            f"&past_days=5&forecast_days=1&timezone=UTC"
        )
        try:
            resp = requests.get(url, timeout=30)
            resp.raise_for_status()
            data = resp.json()["hourly"]

            for i, ts in enumerate(data["time"]):
                cur.execute(
                    """
                    INSERT INTO weather_raw (
                        city, timestamp, temperature, humidity, pressure,
                        wind_speed, rainfall, clouds_pct, visibility
                    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    ON CONFLICT (city, timestamp) DO NOTHING
                    """,
                    (
                        city, ts,
                        data["temperature_2m"][i],
                        data["relativehumidity_2m"][i],
                        data["pressure_msl"][i],
                        data["windspeed_10m"][i],
                        data["precipitation"][i] or 0.0,
                        data["cloudcover"][i],
                        data["visibility"][i] if data.get("visibility") else 10000,
                    ),
                )
                inserted += 1

            conn.commit()
            log.info("Inserted data for %s (%d rows)", city, len(data["time"]))

        except Exception as e:
            conn.rollback()
            log.error("Failed for %s: %s", city, e)

    cur.close()
    conn.close()
    log.info("Total inserted: %d rows", inserted)
    return inserted


def trigger_spark_job(**context):
    """Placeholder: In production, submit PySpark job via SparkSubmitOperator or REST."""
    log.info("Spark feature engineering job would be triggered here.")
    log.info("In production: SparkSubmitOperator → processing/spark_processor.py")


with DAG(
    dag_id="skycast_batch_ingestion",
    default_args=default_args,
    description="Hourly batch weather data ingestion from Open-Meteo",
    schedule_interval="@hourly",
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=["skycast", "ingestion", "weather"],
) as dag:

    ingest_task = PythonOperator(
        task_id="fetch_historical_weather",
        python_callable=fetch_and_store_historical,
        provide_context=True,
    )

    spark_task = PythonOperator(
        task_id="trigger_spark_processing",
        python_callable=trigger_spark_job,
        provide_context=True,
    )

    ingest_task >> spark_task
