"""
SkyCast — LSTM Training Script
Trains a 2-layer LSTM per city using processed weather features.
All runs logged to MLflow with metrics, params, and model artifacts.
"""

import numpy as np
import pandas as pd
import mlflow
import mlflow.keras
import joblib
import os
import logging
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

SEQUENCE_LEN = 24
TARGET_COL   = "temperature"
FEATURE_COLS = [
    "temperature", "humidity", "pressure", "wind_speed", "rainfall",
    "hour_sin", "hour_cos", "month_sin", "month_cos", "is_weekend",
    "temp_lag_1h", "temp_lag_6h", "temp_lag_24h",
    "temp_rolling_mean_6h", "temp_rolling_std_6h",
    "temp_rolling_mean_24h", "rain_rolling_sum_24h",
]

MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")
os.makedirs(MODELS_DIR, exist_ok=True)


def build_sequences(data: np.ndarray, seq_len: int):
    X, y = [], []
    for i in range(len(data) - seq_len):
        X.append(data[i: i + seq_len])
        y.append(data[i + seq_len, 0])  # index 0 = temperature
    return np.array(X), np.array(y)


def build_model(input_shape: tuple) -> Sequential:
    model = Sequential([
        LSTM(128, return_sequences=True, input_shape=input_shape),
        BatchNormalization(),
        Dropout(0.2),
        LSTM(64, return_sequences=False),
        BatchNormalization(),
        Dropout(0.2),
        Dense(32, activation="relu"),
        Dense(1),
    ])
    model.compile(optimizer="adam", loss="mse", metrics=["mae"])
    return model


def inverse_transform_target(scaler: MinMaxScaler, values: np.ndarray, n_features: int) -> np.ndarray:
    dummy = np.zeros((len(values), n_features))
    dummy[:, 0] = values
    return scaler.inverse_transform(dummy)[:, 0]


def train(data_path: str = "data/processed.parquet"):
    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000"))
    mlflow.set_experiment("skycast-lstm")

    df = pd.read_parquet(data_path).sort_values(["city", "timestamp"])
    available_cols = [c for c in FEATURE_COLS if c in df.columns]
    log.info("Using %d features: %s", len(available_cols), available_cols)

    results = {}
    for city, grp in df.groupby("city"):
        log.info("\n%s\nTraining LSTM for: %s\n%s", "="*50, city, "="*50)
        arr = grp[available_cols].dropna().values

        if len(arr) < SEQUENCE_LEN + 50:
            log.warning("Insufficient data for %s (%d rows). Skipping.", city, len(arr))
            continue

        scaler = MinMaxScaler(feature_range=(0, 1))
        scaled = scaler.fit_transform(arr)
        scaler_path = os.path.join(MODELS_DIR, f"scaler_{city.replace(' ', '_')}.pkl")
        joblib.dump(scaler, scaler_path)

        X, y = build_sequences(scaled, SEQUENCE_LEN)
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)

        model = build_model((SEQUENCE_LEN, X.shape[2]))
        model_path = os.path.join(MODELS_DIR, f"lstm_{city.replace(' ', '_')}.h5")

        callbacks = [
            EarlyStopping(patience=10, restore_best_weights=True, verbose=1),
            ReduceLROnPlateau(patience=5, factor=0.5, verbose=1),
            ModelCheckpoint(model_path, save_best_only=True, verbose=0),
        ]

        params = {
            "sequence_len": SEQUENCE_LEN,
            "city": city,
            "n_features": len(available_cols),
            "lstm_units_1": 128,
            "lstm_units_2": 64,
            "dropout": 0.2,
            "optimizer": "adam",
            "train_size": len(X_train),
            "test_size": len(X_test),
        }

        with mlflow.start_run(run_name=f"lstm_{city.replace(' ', '_')}"):
            mlflow.log_params(params)

            history = model.fit(
                X_train, y_train,
                epochs=100,
                batch_size=64,
                validation_split=0.1,
                callbacks=callbacks,
                verbose=1,
            )

            y_pred_scaled = model.predict(X_test).flatten()
            y_pred = inverse_transform_target(scaler, y_pred_scaled, len(available_cols))
            y_true = inverse_transform_target(scaler, y_test, len(available_cols))

            rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
            mae  = float(mean_absolute_error(y_true, y_pred))
            r2   = float(r2_score(y_true, y_pred))

            mlflow.log_metrics({"rmse": rmse, "mae": mae, "r2": r2})
            mlflow.log_metric("val_loss_final", min(history.history["val_loss"]))
            mlflow.keras.log_model(model, artifact_path=f"lstm_{city.replace(' ', '_')}")
            mlflow.log_artifact(scaler_path)

            log.info("[%s] RMSE=%.3f°C  MAE=%.3f°C  R²=%.3f", city, rmse, mae, r2)
            results[city] = {"rmse": rmse, "mae": mae, "r2": r2}

    return results


if __name__ == "__main__":
    results = train()
    print("\n=== TRAINING SUMMARY ===")
    for city, m in results.items():
        print(f"{city:<15} RMSE={m['rmse']:.3f}  MAE={m['mae']:.3f}  R²={m['r2']:.3f}")
