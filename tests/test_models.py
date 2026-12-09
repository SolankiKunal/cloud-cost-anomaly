from pathlib import Path
import json
import pandas as pd
from ml.src.model_loader import (
    load_forecaster,
    load_anomaly_detector,
    load_scaler,
    load_encoder,
    load_metadata,
)
from app.services.ml_service import ml_service


def test_model_artifacts_exist():
    root = Path(__file__).resolve().parents[1]
    model_dir = root / "ml" / "models"
    assert (model_dir / "cost_forecaster.pkl").exists()
    assert (model_dir / "anomaly_detector.pkl").exists()
    assert (model_dir / "scaler.pkl").exists()
    assert (model_dir / "encoder.pkl").exists()
    assert (model_dir / "model_metadata.json").exists()


def test_metadata_contents():
    meta = load_metadata()
    assert meta["forecasting_model"] in {"XGBoost", "Random Forest"}
    assert "forecasting_metrics" in meta
    assert "MAE" in meta["forecasting_metrics"]
    assert "cost_growth_rate" in meta["forecasting_features"]
    assert "leakage_correction_note" in meta


def test_forecaster_predict_via_service():
    sample = pd.DataFrame([{
        "hour": 12,
        "day": 15,
        "day_of_week": 2,
        "week": 10,
        "month": 3,
        "is_weekend": 0,
        "rolling_mean_7": 150.0,
        "rolling_mean_14": 148.0,
        "rolling_std_7": 12.0,
        "previous_day_cost": 152.0,
        "previous_week_cost": 149.0,
        "cost_growth_rate": 0.02,
        "usage_hours": 24.0,
        "data_transfer_gb": 15.0,
        "storage_gb": 200.0,
        "request_count": 10000,
        "cpu_utilization": 35.0,
        "memory_utilization": 45.0,
        "service": "EC2",
        "region": "us-east-1",
        "environment": "production",
        "instance_type": "m5.large",
    }])

    pred = ml_service.predict_cost(sample)
    assert isinstance(pred, float)
    assert pred > 0


def test_anomaly_detection_via_service():
    sample = pd.DataFrame([{
        "daily_cost": 500.0,
        "rolling_mean_7": 120.0,
        "rolling_mean_14": 115.0,
        "rolling_std_7": 15.0,
        "previous_day_cost": 125.0,
        "previous_week_cost": 118.0,
        "usage_hours": 24.0,
        "data_transfer_gb": 50.0,
        "storage_gb": 200.0,
        "request_count": 25000,
        "cpu_utilization": 90.0,
        "memory_utilization": 95.0,
    }])

    res = ml_service.detect_anomaly(sample)
    assert "is_anomaly" in res
    assert "anomaly_score" in res
    assert isinstance(res["is_anomaly"], bool)
    assert isinstance(res["anomaly_score"], float)
