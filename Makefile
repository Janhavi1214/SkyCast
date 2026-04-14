.PHONY: up down logs build train ingest lint clean

## Start all services
up:
	docker-compose up -d
	@echo "✅ All services started"
	@echo "  Frontend  → http://localhost:3000"
	@echo "  API Docs  → http://localhost:8000/docs"
	@echo "  MLflow    → http://localhost:5000"
	@echo "  MinIO     → http://localhost:9001"

## Stop all services
down:
	docker-compose down

## View logs
logs:
	docker-compose logs -f backend

## Rebuild containers
build:
	docker-compose build --no-cache

## Initialise database tables
db-init:
	docker-compose exec backend python -c \
	  "from backend.db.database import Base, engine; Base.metadata.create_all(engine)"

## Start Kafka producer (live streaming)
ingest:
	docker-compose exec backend python ingestion/kafka_producer.py

## Train LSTM models
train-lstm:
	docker-compose exec backend python ml/train_lstm.py

## Train XGBoost models
train-xgb:
	docker-compose exec backend python ml/train_xgboost.py

## Train all models
train: train-lstm train-xgb

## Evaluate models
eval:
	docker-compose exec backend python ml/evaluate.py

## Run Spark feature engineering
spark:
	docker-compose run --rm spark-processor

## Install frontend dependencies locally (for dev)
frontend-install:
	cd frontend && npm install

## Run frontend locally (dev mode)
frontend-dev:
	cd frontend && npm run dev

## Lint Python
lint:
	ruff check backend/ ml/ ingestion/ processing/

## Clean generated artifacts
clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
	cd frontend && rm -rf dist node_modules 2>/dev/null || true
