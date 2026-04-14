"""
SkyCast — Kafka Producer
Polls OpenWeatherMap API every 5 minutes for configured cities
and publishes raw weather records to the 'weather-raw' Kafka topic.
"""

import requests
import json
import time
import os
import logging
from datetime import datetime
from kafka import KafkaProducer
from kafka.errors import KafkaError

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

CITIES = [
    "Mumbai", "Delhi", "London", "New York",
    "Tokyo", "Sydney", "Dubai", "Singapore",
]

API_KEY = os.getenv("OPENWEATHER_API_KEY")
KAFKA_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
TOPIC = "weather-raw"
POLL_INTERVAL = 300  # seconds


def create_producer() -> KafkaProducer:
    return KafkaProducer(
        bootstrap_servers=KAFKA_SERVERS,
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
        retries=5,
        acks="all",
    )


def fetch_weather(city: str) -> dict:
    url = (
        f"https://api.openweathermap.org/data/2.5/weather"
        f"?q={city}&appid={API_KEY}&units=metric"
    )
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    d = r.json()
    return {
        "city": city,
        "timestamp": datetime.utcnow().isoformat(),
        "temperature": d["main"]["temp"],
        "feels_like": d["main"]["feels_like"],
        "temp_min": d["main"]["temp_min"],
        "temp_max": d["main"]["temp_max"],
        "humidity": d["main"]["humidity"],
        "pressure": d["main"]["pressure"],
        "wind_speed": d["wind"]["speed"],
        "wind_deg": d["wind"].get("deg", 0),
        "rainfall_1h": d.get("rain", {}).get("1h", 0.0),
        "snow_1h": d.get("snow", {}).get("1h", 0.0),
        "clouds_pct": d["clouds"]["all"],
        "weather_main": d["weather"][0]["main"],
        "weather_desc": d["weather"][0]["description"],
        "visibility": d.get("visibility", 10000),
        "latitude": d["coord"]["lat"],
        "longitude": d["coord"]["lon"],
    }


def main():
    if not API_KEY:
        raise ValueError("OPENWEATHER_API_KEY is not set in environment.")

    producer = create_producer()
    log.info("Kafka producer started. Streaming %d cities every %ds.", len(CITIES), POLL_INTERVAL)

    while True:
        for city in CITIES:
            try:
                record = fetch_weather(city)
                future = producer.send(TOPIC, record)
                future.get(timeout=10)
                log.info("✓ %s @ %s — %.1f°C", city, record["timestamp"], record["temperature"])
            except KafkaError as e:
                log.error("Kafka error for %s: %s", city, e)
            except requests.RequestException as e:
                log.error("API error for %s: %s", city, e)
            except Exception as e:
                log.error("Unexpected error for %s: %s", city, e)

        producer.flush()
        log.info("Batch sent. Sleeping %ds...", POLL_INTERVAL)
        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    main()
