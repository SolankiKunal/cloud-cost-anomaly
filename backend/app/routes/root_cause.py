from pathlib import Path
from fastapi import APIRouter
import pandas as pd

router = APIRouter(
    prefix="/root-cause",
    tags=["Root Cause Analysis"]
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
EVAL_DIR = PROJECT_ROOT / "ml" / "evaluation"


@router.get("/summary")
def get_service_root_cause_summary():
    file_path = EVAL_DIR / "service_root_cause_summary.csv"
    if not file_path.exists():
        return {"items": []}

    df = pd.read_csv(file_path)
    return {
        "items": df.to_dict(orient="records"),
        "disclaimer": "This analysis identifies operational contributing factors associated with anomalies and does not constitute causal proof.",
    }


@router.get("/factors")
def get_root_cause_factors():
    file_path = EVAL_DIR / "root_cause_factor_analysis.csv"
    if not file_path.exists():
        return {"items": []}

    df = pd.read_csv(file_path)
    # rename Unnamed: 0 if present
    if "Unnamed: 0" in df.columns:
        df = df.rename(columns={"Unnamed: 0": "factor"})
    return {
        "items": df.to_dict(orient="records"),
        "disclaimer": "Contributing factor shift indicates percentage difference in operational metrics during anomaly periods.",
    }


@router.get("/details")
def get_root_cause_details():
    file_path = EVAL_DIR / "root_cause_details.csv"
    if not file_path.exists():
        return {"items": []}

    df = pd.read_csv(file_path)
    return {
        "items": df.to_dict(orient="records"),
        "count": len(df),
    }
