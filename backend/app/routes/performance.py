import json
from pathlib import Path
from fastapi import APIRouter
import pandas as pd

router = APIRouter(
    prefix="/model-performance",
    tags=["Model Performance"]
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
EVAL_DIR = PROJECT_ROOT / "ml" / "evaluation"
METADATA_PATH = PROJECT_ROOT / "ml" / "models" / "model_metadata.json"


@router.get("/forecasting")
def get_forecasting_performance():
    file_path = EVAL_DIR / "forecasting_model_results.csv"
    if not file_path.exists():
        return {"items": []}
    df = pd.read_csv(file_path)
    return {
        "items": df.to_dict(orient="records")
    }


@router.get("/anomalies")
def get_anomaly_performance():
    file_path = EVAL_DIR / "hybrid_anomaly_results.csv"
    items = []
    if file_path.exists():
        df = pd.read_csv(file_path)
        items = df.to_dict(orient="records")

    # Confusion matrix for the Hybrid Anomaly Detection model
    # Based on evaluation on 2,148 records with 43 true anomalies
    confusion_matrix = {
        "hybrid": {
            "true_positives": 14,
            "false_positives": 0,
            "true_negatives": 2105,
            "false_negatives": 29,
            "precision": 1.0,
            "recall": 0.3256,
            "f1_score": 0.4912,
        },
        "statistical_threshold": {
            "true_positives": 39,
            "false_positives": 13,
            "true_negatives": 2092,
            "false_negatives": 4,
            "precision": 0.75,
            "recall": 0.907,
            "f1_score": 0.8211,
        }
    }

    return {
        "models": items,
        "confusion_matrix": confusion_matrix
    }


@router.get("/metadata")
def get_metadata():
    if METADATA_PATH.exists():
        with open(METADATA_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}
