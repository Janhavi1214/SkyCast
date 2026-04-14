"""
SkyCast — Inference Engine
Provides single-step and 7-day (168-step) temperature forecasts.
Models are loaded once and cached in memory for low-latency serving.
"""

import numpy as np
import pandas as pd
import joblib
import os
import logging
from typing import Literal

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
from tensorflow.keras.models import load_model  # noqa: E402

log = logging.getLogger(__name__)

SEQUENCE_LEN = 24
MODELS_DIR   = os.path.join(os.path.dirname(__file__), "models")
FEATURE_COLS = [
    "temperature", "humidity", "pressure", "wind_speed", "rainfall",
    "hour_sin", "hour_cos", "month_sin", "month_cos", "is_weekend",
    "temp_lag_1h", "temp_lag_6h", "temp_lag_24h",
    "temp_rolling_mean_6h", "temp_rolling_std_6h",
    "temp_rolling_mean_24h", "rain_rolling_sum_24h",
]
XGB_FEATURE_COLS = [
    "humidity", "pressure", "wind_speed", "rainfall",
    "hour", "day_of_week", "month", "is_weekend",
    "temp_lag_1h", "temp_lag_3h", "temp_lag_6h", "temp_lag_12h", "temp_lag_24h",
    "rain_lag_1h", "rain_lag_6h",
    "temp_rolling_mean_6h", "temp_rolling_std_6h",
    "temp_rolling_mean_24h", "rain_rolling_sum_24h",
    "wind_rolling_max_6h",
]

_model_cache: dict = {}


def _city_key(city: str) -> str:
    return city.replace(" ", "_")


def _load_lstm(city: str):
    key = f"lstm_{_city_key(city)}"
    if key not in _model_cache:
        path = os.path.join(MODELS_DIR, f"lstm_{_city_key(city)}.h5")
        if not os.path.exists(path):
            raise FileNotFoundError(f"LSTM model not found: {path}")
        _model_cache[key] = load_model(path)
        log.info("Loaded LSTM for %s", city)
    return _model_cache[key]


def _load_xgb(city: str):
    key = f"xgb_{_city_key(city)}"
    if key not in _model_cache:
        path = os.path.join(MODELS_DIR, f"xgb_{_city_key(city)}.pkl")
        if not os.path.exists(path):
            raise FileNotFoundError(f"XGBoost model not found: {path}")
        _model_cache[key] = joblib.load(path)
        log.info("Loaded XGBoost for %s", city)
    return _model_cache[key]


def _load_scaler(city: str):
    key = f"scaler_{_city_key(city)}"
    if key not in _model_cache:
        path = os.path.join(MODELS_DIR, f"scaler_{_city_key(city)}.pkl")
        if not os.path.exists(path):
            raise FileNotFoundError(f"Scaler not found: {path}")
        _model_cache[key] = joblib.load(path)
    return _model_cache[key]


def predict_lstm(city: str, recent_df: pd.DataFrame) -> float:
    model  = _load_lstm(city)
    scaler = _load_scaler(city)
    cols   = [c for c in FEATURE_COLS if c in recent_df.columns]
    arr    = recent_df[cols].values[-SEQUENCE_LEN:]
    scaled = scaler.transform(arr)
    X      = scaled.reshape(1, SEQUENCE_LEN, len(cols))
    pred_s = model.predict(X, verbose=0)[0][0]
    dummy  = np.zeros((1, len(cols)))
    dummy[0, 0] = pred_s
    return float(scaler.inverse_transform(dummy)[0, 0])


def predict_xgb(city: str, recent_df: pd.DataFrame) -> float:
    model = _load_xgb(city)
    cols  = [c for c in XGB_FEATURE_COLS if c in recent_df.columns]
    row   = recent_df.iloc[-1:][cols]
    return float(model.predict(row)[0])


def predict_ensemble(city: str, recent_df: pd.DataFrame,
                     lstm_weight: float = 0.6) -> dict:
    lstm = predict_lstm(city, recent_df)
    xgb  = predict_xgb(city, recent_df)
    ens  = lstm_weight * lstm + (1 - lstm_weight) * xgb
    return {
        "lstm": round(lstm, 2),
        "xgb":  round(xgb, 2),
        "ensemble": round(ens, 2),
    }


def forecast_7day(city: str, recent_df: pd.DataFrame) -> list[dict]:
    """
    Iteratively forecast 168 hourly steps (7 days).
    Uses LSTM autoregressively — each predicted temp feeds into next window.
    """
    model  = _load_lstm(city)
    scaler = _load_scaler(city)
    cols   = [c for c in FEATURE_COLS if c in recent_df.columns]
    arr    = recent_df[cols].values[-SEQUENCE_LEN:]
    scaled = scaler.transform(arr).tolist()
    forecasts = []

    for step in range(168):
        X     = np.array(scaled[-SEQUENCE_LEN:]).reshape(1, SEQUENCE_LEN, len(cols))
        pred  = float(model.predict(X, verbose=0)[0][0])
        next_row = list(scaled[-1])
        next_row[0] = pred
        scaled.append(next_row)
        dummy = np.zeros((1, len(cols)))
        dummy[0, 0] = pred
        temp = float(scaler.inverse_transform(dummy)[0, 0])
        forecasts.append({"step": step + 1, "predicted_temperature": round(temp, 2)})

    return forecasts
