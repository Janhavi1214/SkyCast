"""
SkyCast — Model Evaluation Script
Loads saved models and evaluates them on held-out test data.
Prints a formatted benchmark table.
"""

import numpy as np
import pandas as pd
import joblib
import os
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")
FEATURE_COLS = [
    "temperature", "humidity", "pressure", "wind_speed", "rainfall",
    "hour_sin", "hour_cos", "month_sin", "month_cos", "is_weekend",
    "temp_lag_1h", "temp_lag_6h", "temp_lag_24h",
    "temp_rolling_mean_6h", "temp_rolling_std_6h",
    "temp_rolling_mean_24h", "rain_rolling_sum_24h",
]


def evaluate(data_path: str = "data/processed.parquet"):
    os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
    from tensorflow.keras.models import load_model  # noqa

    df = pd.read_parquet(data_path).sort_values(["city", "timestamp"])
    SEQ = 24
    rows = []

    for city, grp in df.groupby("city"):
        cols = [c for c in FEATURE_COLS if c in grp.columns]
        arr  = grp[cols].dropna().values
        if len(arr) < SEQ + 100:
            continue

        scaler_path = os.path.join(MODELS_DIR, f"scaler_{city.replace(' ', '_')}.pkl")
        lstm_path   = os.path.join(MODELS_DIR, f"lstm_{city.replace(' ', '_')}.h5")
        xgb_path    = os.path.join(MODELS_DIR, f"xgb_{city.replace(' ', '_')}.pkl")

        if not all(os.path.exists(p) for p in [scaler_path, lstm_path]):
            continue

        scaler = joblib.load(scaler_path)
        scaled = scaler.transform(arr)
        split  = int(len(scaled) * 0.8)
        test   = scaled[split:]

        X_test, y_test_s = [], []
        for i in range(len(test) - SEQ):
            X_test.append(test[i: i + SEQ])
            y_test_s.append(test[i + SEQ, 0])
        X_test = np.array(X_test)

        dummy = np.zeros((len(y_test_s), len(cols)))
        dummy[:, 0] = y_test_s
        y_true = scaler.inverse_transform(dummy)[:, 0]

        # LSTM
        model = load_model(lstm_path)
        y_pred_s = model.predict(X_test, verbose=0).flatten()
        dummy[:, 0] = y_pred_s
        y_pred_lstm = scaler.inverse_transform(dummy)[:, 0]
        lstm_rmse = np.sqrt(mean_squared_error(y_true, y_pred_lstm))
        lstm_mae  = mean_absolute_error(y_true, y_pred_lstm)
        lstm_r2   = r2_score(y_true, y_pred_lstm)
        rows.append({"city": city, "model": "LSTM", "rmse": lstm_rmse, "mae": lstm_mae, "r2": lstm_r2})

        # XGBoost
        if os.path.exists(xgb_path):
            xgb_model = joblib.load(xgb_path)
            xgb_cols  = [c for c in grp.columns if c.startswith("temp_lag") or c.startswith("rain_lag") or c in ["humidity","pressure","wind_speed","rainfall","hour","day_of_week","month","is_weekend"]]
            xgb_test  = grp.iloc[split:][xgb_cols].dropna()
            y_xgb     = grp.iloc[split:]["temperature"].loc[xgb_test.index]
            y_pred_xgb = xgb_model.predict(xgb_test)
            xgb_rmse  = np.sqrt(mean_squared_error(y_xgb, y_pred_xgb))
            xgb_mae   = mean_absolute_error(y_xgb, y_pred_xgb)
            xgb_r2    = r2_score(y_xgb, y_pred_xgb)
            rows.append({"city": city, "model": "XGBoost", "rmse": xgb_rmse, "mae": xgb_mae, "r2": xgb_r2})

    results = pd.DataFrame(rows)
    if not results.empty:
        print("\n" + "="*65)
        print(f"{'City':<14} {'Model':<10} {'RMSE':>8} {'MAE':>8} {'R²':>7}")
        print("="*65)
        for _, row in results.iterrows():
            print(f"{row['city']:<14} {row['model']:<10} {row['rmse']:>7.3f}°C {row['mae']:>7.3f}°C {row['r2']:>7.3f}")
        print("="*65)
    return results


if __name__ == "__main__":
    evaluate()
