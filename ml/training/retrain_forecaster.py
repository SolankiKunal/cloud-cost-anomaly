"""
Retrain forecasting models with strictly lagged feature pipeline to eliminate target leakage.
Target: daily_cost
Strictly lagged cost_growth_rate: (cost[t-1] - cost[t-2]) / cost[t-2]
"""

import json
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBRegressor


ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT_DIR / "ml" / "data" / "cloud_cost_data_cleaned.csv"
FEATURES_PATH = ROOT_DIR / "ml" / "data" / "cloud_cost_data_features.csv"
MODELS_DIR = ROOT_DIR / "ml" / "models"
EVAL_DIR = ROOT_DIR / "ml" / "evaluation"


def mean_absolute_percentage_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    mask = y_true != 0
    return float(np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100)


def build_lagged_features(df_clean: pd.DataFrame) -> pd.DataFrame:
    df = df_clean.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values(["service", "timestamp"]).reset_index(drop=True)

    df["hour"] = df["timestamp"].dt.hour
    df["day"] = df["timestamp"].dt.day
    df["day_of_week"] = df["timestamp"].dt.dayofweek
    df["week"] = df["timestamp"].dt.isocalendar().week.astype(int)
    df["month"] = df["timestamp"].dt.month
    df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(int)

    df["previous_day_cost"] = df.groupby("service")["daily_cost"].shift(1)
    df["previous_week_cost"] = df.groupby("service")["daily_cost"].shift(7)
    df["rolling_mean_7"] = df.groupby("service")["daily_cost"].transform(
        lambda x: x.shift(1).rolling(7, min_periods=1).mean()
    )
    df["rolling_mean_14"] = df.groupby("service")["daily_cost"].transform(
        lambda x: x.shift(1).rolling(14, min_periods=1).mean()
    )
    df["rolling_std_7"] = df.groupby("service")["daily_cost"].transform(
        lambda x: x.shift(1).rolling(7, min_periods=2).std()
    )

    # Strictly lagged cost growth rate: (cost[t-1] - cost[t-2]) / cost[t-2]
    df["cost_growth_rate"] = df.groupby("service")["daily_cost"].transform(
        lambda x: (x.shift(1) - x.shift(2)) / x.shift(2)
    ).replace([np.inf, -np.inf], np.nan)

    # Drop warm-up rows where rolling/lag values are NaN
    df = df.dropna(
        subset=["previous_week_cost", "rolling_mean_7", "rolling_mean_14", "cost_growth_rate"]
    ).reset_index(drop=True)

    df = df.sort_values(["timestamp", "service"]).reset_index(drop=True)
    return df


def main():
    print("Loading cleaned dataset...")
    df_raw = pd.read_csv(DATA_PATH)
    df_features = build_lagged_features(df_raw)
    df_features.to_csv(FEATURES_PATH, index=False)
    print(f"Saved feature dataset without leakage to {FEATURES_PATH} (Shape: {df_features.shape})")

    numeric_features = [
        "hour", "day", "day_of_week", "week", "month", "is_weekend",
        "rolling_mean_7", "rolling_mean_14", "rolling_std_7",
        "previous_day_cost", "previous_week_cost", "cost_growth_rate",
        "usage_hours", "data_transfer_gb", "storage_gb", "request_count",
        "cpu_utilization", "memory_utilization"
    ]
    categorical_features = ["service", "region", "environment", "instance_type"]
    target = "daily_cost"

    X = df_features[numeric_features + categorical_features].copy()
    y = df_features[target].copy()

    split_idx = int(len(df_features) * 0.8)
    X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
    y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]
    print(f"Train samples: {len(X_train)}, Test samples: {len(X_test)}")

    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", "passthrough", numeric_features),
            ("categorical", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical_features),
        ]
    )

    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1),
        "XGBoost": XGBRegressor(
            n_estimators=300,
            learning_rate=0.05,
            max_depth=6,
            subsample=0.8,
            colsample_bytree=0.8,
            objective="reg:squarederror",
            random_state=42,
            n_jobs=-1
        ),
    }

    results = []
    trained_pipelines = {}
    test_preds = {}

    for name, model_instance in models.items():
        pipe = Pipeline([
            ("preprocessor", preprocessor),
            ("model", model_instance)
        ])
        pipe.fit(X_train, y_train)
        preds = pipe.predict(X_test)
        mae = float(mean_absolute_error(y_test, preds))
        rmse = float(np.sqrt(mean_squared_error(y_test, preds)))
        mape = float(mean_absolute_percentage_error(y_test.to_numpy(), preds))

        results.append({
            "Model": name,
            "MAE": round(mae, 4),
            "RMSE": round(rmse, 4),
            "MAPE (%)": round(mape, 2)
        })
        trained_pipelines[name] = pipe
        test_preds[name] = preds
        print(f"Model: {name:<20} | MAE: {mae:8.3f} | RMSE: {rmse:8.3f} | MAPE: {mape:6.2f}%")

    # Add baselines on test set
    baselines = [
        ("Previous Day", df_features.iloc[split_idx:]["previous_day_cost"]),
        ("7-Day Moving Average", df_features.iloc[split_idx:]["rolling_mean_7"]),
        ("Previous Week", df_features.iloc[split_idx:]["previous_week_cost"]),
    ]
    for b_name, b_series in baselines:
        b_mae = float(mean_absolute_error(y_test, b_series))
        b_rmse = float(np.sqrt(mean_squared_error(y_test, b_series)))
        b_mape = float(mean_absolute_percentage_error(y_test.to_numpy(), b_series.to_numpy()))
        results.append({
            "Model": b_name,
            "MAE": round(b_mae, 4),
            "RMSE": round(b_rmse, 4),
            "MAPE (%)": round(b_mape, 2)
        })

    results_df = pd.DataFrame(results).sort_values("MAE").reset_index(drop=True)
    eval_csv = EVAL_DIR / "forecasting_model_results.csv"
    results_df.to_csv(eval_csv, index=False)
    print(f"\nSaved evaluation results to {eval_csv}:\n{results_df}")

    # Best ML model selection (among ML models)
    ml_results = [r for r in results if r["Model"] in models]
    best_ml = sorted(ml_results, key=lambda x: x["MAE"])[0]
    best_model_name = best_ml["Model"]
    print(f"\nBest ML model selected: {best_model_name} (MAE: {best_ml['MAE']})")

    best_pipeline = trained_pipelines[best_model_name]
    best_preds = test_preds[best_model_name]

    # Save test predictions
    test_pred_df = pd.DataFrame({
        "timestamp": df_features.iloc[split_idx:]["timestamp"].dt.strftime("%Y-%m-%d").values,
        "service": df_features.iloc[split_idx:]["service"].values,
        "actual_cost": y_test.values,
        "predicted_cost": np.round(best_preds, 2),
        "error": np.round(best_preds - y_test.values, 2),
        "absolute_error": np.round(np.abs(best_preds - y_test.values), 2),
    })
    test_pred_csv = EVAL_DIR / "test_predictions.csv"
    test_pred_df.to_csv(test_pred_csv, index=False)
    print(f"Saved test predictions to {test_pred_csv}")

    # Serialize artifacts
    forecaster_path = MODELS_DIR / "cost_forecaster.pkl"
    joblib.dump(best_pipeline, forecaster_path)
    print(f"Saved {forecaster_path}")

    # Fitted encoder and scaler
    fitted_prep = best_pipeline.named_steps["preprocessor"]
    fitted_encoder = fitted_prep.named_transformers_["categorical"]
    joblib.dump(fitted_encoder, MODELS_DIR / "encoder.pkl")
    
    # Save standard scaler on numeric features for downstream reference
    scaler = StandardScaler()
    scaler.fit(X_train[numeric_features])
    joblib.dump(scaler, MODELS_DIR / "scaler.pkl")

    # Update metadata
    metadata = {
        "project": "Cloud Cost Anomaly Prediction Using Machine Learning",
        "model_version": "2.0.0-leakage-corrected",
        "created_at": datetime.now().isoformat(),
        "forecasting_model": best_model_name,
        "forecasting_artifact": "cost_forecaster.pkl",
        "anomaly_artifact": "anomaly_detector.pkl",
        "scaler_artifact": "scaler.pkl",
        "encoder_artifact": "encoder.pkl",
        "forecasting_target": "daily_cost",
        "anomaly_algorithm": "Isolation Forest",
        "random_state": 42,
        "leakage_correction_note": "cost_growth_rate is strictly lagged: (cost[t-1] - cost[t-2]) / cost[t-2]",
        "forecasting_metrics": {
            "MAE": best_ml["MAE"],
            "RMSE": best_ml["RMSE"],
            "MAPE": best_ml["MAPE (%)"],
        },
        "forecasting_features": numeric_features + categorical_features,
        "anomaly_features": [
            "daily_cost", "rolling_mean_7", "rolling_mean_14", "rolling_std_7",
            "previous_day_cost", "previous_week_cost", "usage_hours",
            "data_transfer_gb", "storage_gb", "request_count",
            "cpu_utilization", "memory_utilization"
        ]
    }
    with open(MODELS_DIR / "model_metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=4)
    print("Updated model_metadata.json successfully.")


if __name__ == "__main__":
    main()
