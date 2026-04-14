from fastapi import APIRouter, Query
from backend.db.crud import get_weather_history
import logging

log = logging.getLogger(__name__)
router = APIRouter()


@router.get("/{city}")
def get_history(
    city: str,
    days: int = Query(default=30, ge=1, le=365, description="Number of days of history"),
    limit: int = Query(default=720, ge=1, le=8760, description="Max records to return"),
):
    """
    Returns historical weather records from PostgreSQL.
    Defaults to last 30 days, max 720 records.
    """
    records = get_weather_history(city, days=days, limit=limit)
    return {
        "city": city,
        "days_requested": days,
        "count": len(records),
        "records": records,
    }
