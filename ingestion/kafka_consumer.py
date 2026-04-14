"""
SkyCast — Kafka Consumer
Reads from 'weather-raw' topic and writes records to PostgreSQL.
Run alongside the producer for real-time DB ingestion.
"""

import json
import os
import logging
import psycopg2
from kafka import KafkaConsumer

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

KAFKA_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
POSTGRES_URL = os.getenv("POSTGRES_URL")
TOPIC = "weather-raw"


def get_conn():
    return psycopg2.connect(POSTGRES_URL)


def main():
    consumer = KafkaConsumer(
        TOPIC,
        bootstrap_servers=KAFKA_SERVERS,
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
        auto_offset_reset="earliest",
        group_id="skycast-consumer-group",
        enable_auto_commit=True,
    )

    conn = get_conn()
    cur = conn.cursor()
    log.info("Consumer started. Waiting for messages...")

    for message in consumer:
        r = message.value
        try:
            cur.execute(
                """
                INSERT INTO weather_raw (
                    city, timestamp, temperature, feels_like, humidity,
                    pressure, wind_speed, rainfall, clouds_pct,
                    weather_main, visibility, latitude, longitude
                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT (city, timestamp) DO NOTHING
                """,
                (
                    r["city"], r["timestamp"], r["temperature"], r["feels_like"],
                    r["humidity"], r["pressure"], r["wind_speed"], r["rainfall_1h"],
                    r["clouds_pct"], r["weather_main"], r["visibility"],
                    r["latitude"], r["longitude"],
                ),
            )
            conn.commit()
            log.info("Inserted: %s @ %s", r["city"], r["timestamp"])
        except Exception as e:
            conn.rollback()
            log.error("DB insert failed: %s", e)


if __name__ == "__main__":
    main()
