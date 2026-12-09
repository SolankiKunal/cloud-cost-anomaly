from pathlib import Path
import json
import joblib


PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_DIR = PROJECT_ROOT / "ml" / "models"


def load_forecaster():
    path = MODEL_DIR / "cost_forecaster.pkl"

    if not path.exists():
        raise FileNotFoundError(
            f"Forecasting model not found: {path}"
        )

    return joblib.load(path)


def load_anomaly_detector():
    path = MODEL_DIR / "anomaly_detector.pkl"

    if not path.exists():
        raise FileNotFoundError(
            f"Anomaly detector not found: {path}"
        )

    return joblib.load(path)


def load_scaler():
    path = MODEL_DIR / "scaler.pkl"

    if not path.exists():
        raise FileNotFoundError(
            f"Scaler not found: {path}"
        )

    return joblib.load(path)


def load_encoder():
    path = MODEL_DIR / "encoder.pkl"

    if not path.exists():
        raise FileNotFoundError(
            f"Encoder not found: {path}"
        )

    return joblib.load(path)


def load_metadata():
    path = MODEL_DIR / "model_metadata.json"

    if not path.exists():
        raise FileNotFoundError(
            f"Metadata not found: {path}"
        )

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)