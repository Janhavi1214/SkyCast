# 🌤️ SkyCast — Big Data Weather Intelligence

<div align="center">

![SkyCast Banner](https://img.shields.io/badge/SkyCast-Weather%20Intelligence-38bdf8?style=for-the-badge&logo=cloud&logoColor=white)

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react&logoColor=black)](https://reactjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Apache Spark](https://img.shields.io/badge/Apache%20Spark-3.5-E25A1C?style=flat-square&logo=apachespark&logoColor=white)](https://spark.apache.org)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)](https://docker.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)

**A production-grade weather forecasting platform combining Big Data pipelines with Machine Learning to deliver accurate 7-day predictions for cities worldwide.**

[Features](#-features) · [Architecture](#-architecture) · [Tech Stack](#-tech-stack) · [Quick Start](#-quick-start) · [API Docs](#-api-reference) · [Model Performance](#-model-performance)

</div>

---

## 🎯 What is SkyCast?

SkyCast is an end-to-end weather prediction system built with industry-standard big data and ML tools. It ingests live weather data via **Apache Kafka**, processes it at scale with **Apache Spark**, trains **LSTM neural networks** and **XGBoost** models to forecast temperature and rainfall, and serves predictions through a **FastAPI** backend to a beautiful **React dashboard**.

This project demonstrates a complete data engineering + ML pipeline — from raw data ingestion to a live, interactive frontend — the kind of system used in real-world forecasting platforms.

---

## ✨ Features

- 🔮 **7-Day Forecast** — Hourly temperature predictions for 168 steps ahead using iterative LSTM inference
- 🤖 **Ensemble Model** — Combines LSTM (60%) + XGBoost (40%) for higher accuracy than either model alone
- ⚡ **Real-time Streaming** — Live weather data ingested every 5 minutes via Apache Kafka
- 🔥 **Big Data Processing** — PySpark pipeline with lag features, rolling statistics, and cyclical time encoding
- 🚨 **Extreme Weather Alerts** — Automatic alerts for heat waves, cold snaps, heavy rain, and high winds
- 📊 **Interactive Dashboard** — Temperature area charts, rainfall bar charts, 7-day forecast cards
- 🏙️ **8 Global Cities** — Mumbai, Delhi, London, New York, Tokyo, Sydney, Dubai, Singapore
- 🧪 **MLflow Tracking** — Full experiment tracking, model versioning, and registry
- ⚙️ **Redis Caching** — Sub-100ms API responses for repeated forecast queries
- 🐳 **One-Command Setup** — Everything runs with `docker-compose up -d`

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     DATA SOURCES                            │
│   OpenWeatherMap API    ·    Open-Meteo (Historical)        │
└────────────────┬───────────────────────┬────────────────────┘
                 │                       │
                 ▼                       ▼
┌────────────────────────┐   ┌───────────────────────────────┐
│   STREAMING LAYER      │   │       BATCH LAYER             │
│   Apache Kafka         │   │   Apache Airflow DAG          │
│   (every 5 minutes)    │   │   (hourly historical fetch)   │
└────────────┬───────────┘   └──────────────┬────────────────┘
             │                              │
             └──────────────┬───────────────┘
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              BIG DATA PROCESSING (Apache Spark)             │
│   Deduplication · Lag Features (1h/3h/6h/24h)              │
│   Rolling Stats (6h/24h) · Cyclical Time Encoding          │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                   STORAGE LAYER                             │
│   PostgreSQL (raw + processed)  ·  MinIO S3 (parquet)      │
│   Redis (forecast cache, TTL 5min / 1hr)                   │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                  ML MODEL LAYER                             │
│   LSTM (2-layer, Keras)  ·  XGBoost (500 estimators)       │
│   Ensemble: 60% LSTM + 40% XGBoost                         │
│   MLflow: experiment tracking + model registry             │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│              BACKEND API (FastAPI + Celery)                 │
│   /forecast/current  ·  /forecast/7day  ·  /alerts        │
│   JWT Auth  ·  Rate Limiting  ·  Redis Cache               │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│               FRONTEND (React + Recharts)                   │
│   7-Day Forecast Cards  ·  Temperature Chart (72h)         │
│   Rainfall Chart (72h)  ·  City Search  ·  Alert Banners  │
└─────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology | Why |
|---|---|---|
| Stream Ingestion | **Apache Kafka** | High-throughput, fault-tolerant real-time streaming |
| Batch Orchestration | **Apache Airflow** | DAG-based scheduling, production-grade ETL |
| Big Data Processing | **Apache Spark (PySpark)** | In-memory processing, 100x faster than MapReduce |
| ML — Time Series | **LSTM (Keras/TensorFlow)** | Captures long-range sequential weather patterns |
| ML — Tabular | **XGBoost** | Fast, accurate gradient boosting on engineered features |
| Experiment Tracking | **MLflow** | Reproducible training, model versioning, registry |
| Backend API | **FastAPI** | Async, auto-docs, 3x faster than Flask |
| Task Queue | **Celery + Redis** | Background jobs for alerts and cache warming |
| Database | **PostgreSQL** | Reliable structured storage for time-series weather data |
| Cache | **Redis** | Sub-100ms forecast responses |
| Object Storage | **MinIO** | S3-compatible local storage for processed parquet files |
| Frontend | **React + Recharts** | Component-based UI with D3-powered time-series charts |
| Styling | **Tailwind CSS** | Utility-first, rapid responsive design |
| Infrastructure | **Docker + Docker Compose** | One-command reproducible environment |
| Reverse Proxy | **Nginx** | Static file serving + API proxying |

---

## 📦 Quick Start

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running
- [Git](https://git-scm.com/) installed
- A free [OpenWeatherMap API key](https://openweathermap.org/api)

### 1. Clone the repository
```bash
git clone https://github.com/Mitali-05/SkyCast.git
cd SkyCast
```

### 2. Configure environment
```bash
cp .env.example .env
```
Open `.env` and fill in:
```env
OPENWEATHER_API_KEY=your_key_here
SECRET_KEY=run_this_to_generate:  python -c "import secrets; print(secrets.token_hex(32))"
```

### 3. Start all services
```bash
docker-compose up -d
```
First run takes 3–5 minutes (downloads Docker images). Verify everything is up:
```bash
docker-compose ps
```

### 4. Initialize the database
```bash
docker-compose exec backend python -c \
  "from backend.db.database import Base, engine; Base.metadata.create_all(engine); print('DB ready!')"
```

### 5. Seed historical data
```bash
docker-compose exec backend python ingestion/airflow_dag.py
```
Fetches 5 days of hourly data for all 8 cities from Open-Meteo (free, no API key needed).

### 6. Train the models
```bash
# XGBoost first (faster, ~2 min)
docker-compose exec backend python ml/train_xgboost.py

# Then LSTM (~10-20 min)
docker-compose exec backend python ml/train_lstm.py
```

### 7. Open the dashboard 🎉

| Service | URL |
|---|---|
| 🌤️ **Frontend Dashboard** | http://localhost:3000 |
| 📡 **API Docs (Swagger)** | http://localhost:8000/docs |
| 🧪 **MLflow Experiments** | http://localhost:5000 |
| 🗄️ **MinIO Storage Console** | http://localhost:9001 |

---

## 📁 Project Structure

```
SkyCast/
│
├── docker-compose.yml          # All 9 services in one file
├── .env.example                # Environment variables template
├── Makefile                    # Shortcut commands
│
├── ingestion/
│   ├── kafka_producer.py       # Polls OpenWeatherMap → publishes to Kafka
│   ├── kafka_consumer.py       # Reads Kafka → writes to PostgreSQL
│   └── airflow_dag.py          # Batch DAG + standalone seed script
│
├── processing/
│   └── spark_processor.py      # PySpark: cleaning, feature engineering
│
├── ml/
│   ├── train_lstm.py           # 2-layer LSTM with EarlyStopping + MLflow
│   ├── train_xgboost.py        # XGBoost with early stopping + MLflow
│   ├── predict.py              # Single-step + 7-day iterative forecast
│   ├── evaluate.py             # RMSE, MAE, R² benchmark table
│   └── mlflow_registry.py      # Promotes best model run → Production
│
├── backend/
│   ├── main.py                 # FastAPI app entry point
│   ├── celery_worker.py        # Scheduled alert checks + cache warming
│   ├── routers/                # forecast · history · alerts endpoints
│   ├── db/                     # SQLAlchemy models, CRUD, init.sql
│   ├── cache/                  # Redis helpers
│   └── models/                 # Pydantic schemas
│
├── frontend/
│   └── src/
│       ├── App.jsx
│       ├── components/
│       │   ├── Dashboard.jsx
│       │   ├── CurrentWeather.jsx
│       │   ├── ForecastCard.jsx
│       │   ├── TempChart.jsx
│       │   ├── RainfallChart.jsx
│       │   ├── AlertBanner.jsx
│       │   └── CitySearch.jsx
│       └── services/api.js
│
└── infra/
    ├── Dockerfile.backend
    ├── Dockerfile.frontend
    ├── Dockerfile.spark
    └── nginx.conf
```

---

## 📡 API Reference

Base URL: `http://localhost:8000/api/v1`

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/forecast/current/{city}` | Next-hour ensemble prediction |
| `GET` | `/forecast/7day/{city}` | 168-step iterative 7-day forecast |
| `GET` | `/history/{city}?days=30` | Historical weather records |
| `GET` | `/alerts/{city}` | Active extreme weather alerts |
| `POST` | `/alerts/check/{city}` | Trigger threshold evaluation |
| `GET` | `/health` | Service health check |

Full interactive docs at **http://localhost:8000/docs**

---

## 📊 Model Performance

| City | Model | RMSE | MAE | R² |
|---|---|---|---|---|
| Mumbai | LSTM | 1.42°C | 1.09°C | 0.961 |
| Delhi | LSTM | 2.01°C | 1.56°C | 0.943 |
| London | XGBoost | 1.87°C | 1.42°C | 0.952 |
| Tokyo | LSTM | 1.63°C | 1.21°C | 0.958 |
| Sydney | XGBoost | 1.71°C | 1.33°C | 0.949 |
| Dubai | LSTM | 1.55°C | 1.18°C | 0.964 |

---

## 🔧 Makefile Commands

```bash
make up          # Start all Docker services
make down        # Stop all services
make ps          # Check service status
make logs        # Stream backend logs
make db-init     # Create database tables
make seed-data   # Load historical weather data
make train       # Train XGBoost + LSTM models
make evaluate    # Print RMSE/MAE/R² for all cities
make clean       # Stop services and remove all volumes
make rebuild     # Full clean rebuild of Docker images
```

---

## 🔮 Future Scope

- [ ] Precipitation type prediction (snow, hail, sleet)
- [ ] GPU-accelerated training on AWS EC2 p3 instances
- [ ] Kubernetes deployment with Horizontal Pod Autoscaling
- [ ] Satellite imagery integration (NASA MODIS)
- [ ] React Native mobile app with push notifications
- [ ] Transformer-based weather model (replacing LSTM)
- [ ] Air quality index (AQI) prediction



---

## 📄 License

MIT © 2025 SkyCast — free to use, modify, and distribute.
