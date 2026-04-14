from fastapi import APIRouter
from backend.db.crud import get_active_alerts, get_latest_weather_row, create_alert
import logging

log = logging.getLogger(__name__)
router = APIRouter()

THRESHOLDS = {
    "extreme_heat": {"field": "temperature", "op": ">",  "value": 42.0, "label": "Extreme Heat Warning"},
    "heavy_rain":   {"field": "rainfall",    "op": ">",  "value": 50.0, "label": "Heavy Rainfall Alert"},
    "high_wind":    {"field": "wind_speed",  "op": ">",  "value": 20.0, "label": "High Wind Advisory"},
    "cold_wave":    {"field": "temperature", "op": "<",  "value": 2.0,  "label": "Cold Wave Warning"},
}


@router.get("/{city}")
def get_city_alerts(city: str):
    """Returns all active weather alerts for the city."""
    alerts = get_active_alerts(city)
    return {"city": city, "alerts": alerts, "count": len(alerts)}


@router.post("/check/{city}")
def check_and_create_alerts(city: str):
    """
    Called by Celery every 15 minutes.
    Evaluates current conditions against thresholds and creates alert records.
    """
    row = get_latest_weather_row(city)
    if not row:
        return {"city": city, "message": "No recent data found."}

    triggered = []
    for alert_type, rule in THRESHOLDS.items():
        val = row.get(rule["field"])
        if val is None:
            continue
        condition = (rule["op"] == ">" and val > rule["value"]) or \
                    (rule["op"] == "<" and val < rule["value"])
        if condition:
            create_alert(city=city, alert_type=alert_type,
                         label=rule["label"], value=val)
            triggered.append({"type": alert_type, "label": rule["label"], "value": val})
            log.warning("ALERT [%s] %s — value=%.2f", city, rule["label"], val)

    return {
        "city": city,
        "checked_at": row.get("timestamp"),
        "triggered": triggered,
        "count": len(triggered),
    }
