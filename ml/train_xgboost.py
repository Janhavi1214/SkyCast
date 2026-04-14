"""
SkyCast — XGBoost Training Script
Trains an XGBoost regressor per city using tabular lag features.
"""

import numpy as np
import pandas as pd
import xgboost as xgb
import mlflow
import mlflow.xgboost
import joblib
import os
import logging
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

FEATURE_COLS = [
    "humidity", "pressure", "wind_speed", "rainfall",
    "hour", "day_of_week", "month", "is_weekend",
    "temp_lag_1h", "temp_lag_3h", "temp_lag_6h", "temp_lag_12h", "temp_lag_24h",
    "rain_lag_1h", "rain_lag_6h",
    "temp_rolling_mean_6h", "temp_rolling_std_6h",
    "temp_rolling_mean_24h", "rain_rolling_sum_24h",
    "wind_rolling_max_6h",
]
TARGET_COL = "temperature"
MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")
os.makedirs(MODELS_DIR, exist_ok=True)


def train(data_path: str = "data/processed.parquet"):
    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000"))
    mlflow.set_experiment("skycast-xgboost")

    df = pd.read_parquet(data_path)
    available = [c for c in FEATURE_COLS if c in df.columns]
    df = df.dropna(subset=available + [TARGET_COL])
    log.info("Using %d features", len(available))

    results = {}
    for city, grp in df.groupby("city"):
        log.info("\n%s\nTraining XGBoost for: %s\n%s", "="*50, city, "="*50)
        grp = grp.sort_values("timestamp")
        X = grp[available]
        y = grp[TARGET_COL]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)

        params = {
            "n_estimators": 500,
            "max_depth": 6,
            "learning_rate": 0.05,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "min_child_weight": 3,
            "gamma": 0.1,
            "reg_alpha": 0.1,
            "reg_lambda": 1.0,
            "tree_method": "hist",
            "early_stopping_rounds": 20,
            "eval_metric": "rmse",
            "random_state": 42,
        }

        with mlflow.start_run(run_name=f"xgb_{city.replace(' ', '_')}"):
            mlflow.log_params({**params, "city": city, "n_features": len(available)})

            model = xgb.XGBRegressor(**params)
            model.fit(
                X_train, y_train,
                eval_set=[(X_test, y_test)],
                verbose=50,
            )

            y_pred = model.predict(X_test)
            rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))
            mae  = float(mean_absolute_error(y_test, y_pred))
            r2   = float(r2_score(y_test, y_pred))

            mlflow.log_metrics({"rmse": rmse, "mae": mae, "r2": r2})
            mlflow.xgboost.log_model(model, artifact_path=f"xgb_{city.replace(' ', '_')}")

            model_path = os.path.join(MODELS_DIR, f"xgb_{city.replace(' ', '_')}.pkl")
            joblib.dump(model, model_path)
            mlflow.log_artifact(model_path)

            log.info("[%s] RMSE=%.3f°C  MAE=%.3f°C  R²=%.3f", city, rmse, mae, r2)
            results[city] = {"rmse": rmse, "mae": mae, "r2": r2}

    return results


if __name__ == "__main__":
    results = train()
    print("\n=== XGBOOST TRAINING SUMMARY ===")
    for city, m in results.items():
        print(f"{city:<15} RMSE={m['rmse']:.3f}  MAE={m['mae']:.3f}  R²={m['r2']:.3f}")
