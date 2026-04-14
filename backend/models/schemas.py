from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ForecastResponse(BaseModel):
    city: str
    lstm_prediction: float
    xgb_prediction: float
    ensemble: float
    unit: str = "°C"


class ForecastStep(BaseModel):
    step: int
    predicted_temperature: float


class SevenDayResponse(BaseModel):
    city: str
    forecast: list[ForecastStep]
    steps: int


class WeatherRecord(BaseModel):
    city: str
    timestamp: datetime
    temperature: float
    humidity: float
    pressure: float
    wind_speed: float
    rainfall: float
    weather_main: Optional[str] = None


class AlertRecord(BaseModel):
    id: Optional[int] = None
    city: str
    alert_type: str
    label: str
    value: Optional[float] = None
    active: bool = True
    created_at: Optional[datetime] = None


class HistoryResponse(BaseModel):
    city: str
    days_requested: int
    count: int
    records: list[WeatherRecord]
