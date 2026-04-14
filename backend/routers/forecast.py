from fastapi import APIRouter, HTTPException
from backend.cache.redis_client import get_cached, set_cached
from backend.db.crud import get_recent_weather
from ml.predict import predict_ensemble, forecast_7day
import pandas as pd
import json
import logging

log = logging.getLogger(__name__)
router = APIRouter()


@router.get("/current/{city}")
async def current_forecast(city: str):
    """
    Returns the ensemble next-hour temperature prediction for the given city.
    Result is cached in Redis for 5 minutes.
    """
    cache_key = f"forecast:current:{city.lower().replace(' ', '_')}"
    cached = get_cached(cache_key)
    if cached:
        return json.loads(cached)

    records = get_recent_weather(city, hours=24)
    if len(records) < 24:
        raise HTTPException(
            status_code=422,
            detail=f"Not enough data for '{city}'. Need 24 hours of records, found {len(records)}."
        )

    df = pd.DataFrame(records)
    try:
        preds = predict_ensemble(city, df)
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=f"Model not ready: {str(e)}")

    result = {
        "city": city,
        "lstm_prediction": preds["lstm"],
        "xgb_prediction":  preds["xgb"],
        "ensemble":        preds["ensemble"],
        "unit": "°C",
        "cached": False,
    }
    set_cached(cache_key, json.dumps(result), ttl=300)
    return result


@router.get("/7day/{city}")
async def seven_day_forecast(city: str):
    """
    Returns 168-step hourly temperature forecast (7 days) using iterative LSTM.
    Cached in Redis for 1 hour.
    """
    cache_key = f"forecast:7day:{city.lower().replace(' ', '_')}"
    cached = get_cached(cache_key)
    if cached:
        return json.loads(cached)

    records = get_recent_weather(city, hours=24)
    if len(records) < 24:
        raise HTTPException(
            status_code=422,
            detail=f"Not enough data for '{city}'."
        )

    df = pd.DataFrame(records)
    try:
        forecast = forecast_7day(city, df)
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=f"Model not ready: {str(e)}")

    result = {"city": city, "forecast": forecast, "steps": len(forecast)}
    set_cached(cache_key, json.dumps(result), ttl=3600)
    return result
