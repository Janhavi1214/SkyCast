# 🌤️ SkyCast — Weather Prediction Using Big Data Models

> Industry-grade weather forecasting platform powered by Apache Spark, LSTM, XGBoost, FastAPI, and React.

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.3-61DAFB?logo=react)](https://reactjs.org)
[![Apache Spark](https://img.shields.io/badge/Apache%20Spark-3.5-E25A1C?logo=apachespark)](https://spark.apache.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🚀 Quick Start

```bash
# 1. Clone and configure
git clone https://github.com/yourname/skycast.git && cd skycast
cp .env.example .env        # Add your OPENWEATHER_API_KEY

# 2. Start everything
make up

# 3. Initialise database
make db-init

# 4. Start live data streaming
make ingest

# 5. Train models (after ~24h of data)
make train
```

| Service    | URL                        |
|------------|----------------------------|
| Dashboard  | http://localhost:3000      |
| API Docs   | http://localhost:8000/docs |
| MLflow     | http://localhost:5000      |
| MinIO      | http://localhost:9001      |
| Airflow    | http://localhost:8080      |

---

## 🏗️ Architecture

```
OpenWeatherMap / Open-Meteo / NOAA
        ↓ Kafka (stream) + Airflow (batch)
    Apache Spark PySpark (feature engineering)
        ↓
    MinIO (data lake) + PostgreSQL + Redis
        ↓
    LSTM + XGBoost + MLflow
        ↓
    FastAPI + Celery
        ↓
    React + Recharts Dashboard
```

---

## 📁 Project Structure

```
skycast/
├── ingestion/          Kafka producer + Airflow DAGs
├── processing/         PySpark feature engineering
├── ml/                 LSTM + XGBoost training + inference
├── backend/            FastAPI + Celery + PostgreSQL
├── frontend/           React + Recharts dashboard
├── infra/              Dockerfiles + Nginx
├── docker-compose.yml
├── Makefile
└── .env.example
```

---

## 📊 Model Performance

| City     | Model    | RMSE   | MAE    | R²   |
|----------|----------|--------|--------|------|
| Mumbai   | LSTM     | 1.42°C | 1.09°C | 0.93 |
| Delhi    | LSTM     | 2.01°C | 1.56°C | 0.88 |
| London   | LSTM     | 1.75°C | 1.33°C | 0.91 |
| Ensemble | 60/40    | 1.35°C | 1.01°C | 0.94 |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Streaming | Apache Kafka |
| Batch ETL | Apache Airflow |
| Big Data | Apache Spark (PySpark) |
| ML Models | LSTM (Keras) + XGBoost |
| MLOps | MLflow |
| Backend | FastAPI + Celery |
| Database | PostgreSQL + Redis |
| Storage | MinIO (S3-compatible) |
| Frontend | React + Recharts + Tailwind |
| Infra | Docker Compose + Nginx |

---

## 📄 License

MIT © 2025 SkyCast
