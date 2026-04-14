"""
SkyCast — Celery Worker
Background tasks: alert checking every 15 min, cache warming every hour.
"""

from celery import Celery
from celery.schedules import crontab
import os
import logging
import requests

log = logging.getLogger(__name__)

CELERY_BROKER  = os.getenv("CELERY_BROKER_URL",  "redis://localhost:6379/1")
CELERY_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/2")
API_BASE       = os.getenv("API_BASE_URL", "http://localhost:8000/api/v1")

CITIES = ["Mumbai", "Delhi", "London", "New York", "Tokyo", "Sydney", "Dubai", "Singapore"]

app = Celery("skycast", broker=CELERY_BROKER, backend=CELERY_BACKEND)

app.conf.beat_schedule = {
    "check-alerts-every-15-min": {
        "task":     "backend.celery_worker.check_all_alerts",
        "schedule": crontab(minute="*/15"),
    },
    "warm-cache-every-hour": {
        "task":     "backend.celery_worker.warm_forecast_cache",
        "schedule": crontab(minute=0),
    },
}
app.conf.timezone = "UTC"


@app.task(name="backend.celery_worker.check_all_alerts")
def check_all_alerts():
    log.info("Running alert check for %d cities...", len(CITIES))
    for city in CITIES:
        try:
            r = requests.post(f"{API_BASE}/alerts/check/{city}", timeout=10)
            data = r.json()
            if data.get("triggered"):
                log.warning("Alerts triggered for %s: %s", city, data["triggered"])
        except Exception as e:
            log.error("Alert check failed for %s: %s", city, e)


@app.task(name="backend.celery_worker.warm_forecast_cache")
def warm_forecast_cache():
    log.info("Warming forecast cache for %d cities...", len(CITIES))
    for city in CITIES:
        try:
            requests.get(f"{API_BASE}/forecast/current/{city}", timeout=30)
            log.info("Warmed current forecast: %s", city)
        except Exception as e:
            log.error("Cache warm failed for %s: %s", city, e)


if __name__ == "__main__":
    app.start()
