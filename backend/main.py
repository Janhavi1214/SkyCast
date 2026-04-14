"""
SkyCast — FastAPI Application Entry Point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from backend.db.database import engine, Base
from backend.routers import forecast, history, alerts

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)
log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("Starting SkyCast API...")
    Base.metadata.create_all(bind=engine)
    log.info("Database tables initialised.")
    yield
    log.info("Shutting down SkyCast API.")


app = FastAPI(
    title="SkyCast API",
    description=(
        "Production-grade weather prediction API powered by "
        "LSTM + XGBoost + Apache Spark + FastAPI."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(forecast.router, prefix="/api/v1/forecast", tags=["Forecast"])
app.include_router(history.router,  prefix="/api/v1/history",  tags=["History"])
app.include_router(alerts.router,   prefix="/api/v1/alerts",   tags=["Alerts"])


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "SkyCast API", "version": "1.0.0"}
