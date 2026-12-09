"""
Database ingestion pipeline for cloud cost observations, anomalies, and model runs.
Validates timestamp, service, region, usage, and cost to ensure data integrity.
Prevents duplicate ingestion.
"""

import json
from datetime import datetime, date
from pathlib import Path
import pandas as pd
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine, Base
from app.models.cloud_cost import CloudCost
from app.models.anomaly import Anomaly
from app.models.prediction import Prediction
from app.models.model_run import ModelRun


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_CLEANED_PATH = PROJECT_ROOT / "ml" / "data" / "cloud_cost_data_cleaned.csv"
HYBRID_ANOMALY_PATH = PROJECT_ROOT / "ml" / "data" / "cloud_cost_data_hybrid_anomaly.csv"
TEST_PREDS_PATH = PROJECT_ROOT / "ml" / "evaluation" / "test_predictions.csv"
METADATA_PATH = PROJECT_ROOT / "ml" / "models" / "model_metadata.json"

ALLOWED_SERVICES = {"EC2", "S3", "RDS", "Lambda", "EBS", "CloudFront"}


def validate_and_ingest_costs(db: Session) -> int:
    """Ingest cloud costs if not already present."""
    existing_count = db.query(CloudCost).count()
    if existing_count > 0:
        return existing_count

    if not DATA_CLEANED_PATH.exists():
        raise FileNotFoundError(f"Cleaned dataset not found at {DATA_CLEANED_PATH}")

    df = pd.read_csv(DATA_CLEANED_PATH)
    
    # Validation
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["timestamp", "service", "region", "usage_hours", "daily_cost"])
    
    # Filter valid services and non-negative values
    df = df[df["service"].isin(ALLOWED_SERVICES)]
    df = df[(df["usage_hours"] >= 0) & (df["daily_cost"] >= 0)]

    records = [
        CloudCost(
            timestamp=row["timestamp"].to_pydatetime(),
            service=str(row["service"]),
            region=str(row["region"]),
            usage=float(row["usage_hours"]),
            cost=float(row["daily_cost"]),
        )
        for _, row in df.iterrows()
    ]

    db.bulk_save_objects(records)
    db.commit()
    return len(records)


def ingest_anomalies(db: Session) -> int:
    """Ingest detected anomalies if not already present."""
    existing_count = db.query(Anomaly).count()
    if existing_count > 0:
        return existing_count

    if not HYBRID_ANOMALY_PATH.exists():
        return 0

    df = pd.read_csv(HYBRID_ANOMALY_PATH)
    # Filter detected hybrid anomalies
    anomalies_df = df[df["hybrid_prediction"] == 1].copy()

    records = []
    for _, row in anomalies_df.iterrows():
        ts = pd.to_datetime(row["timestamp"]).to_pydatetime()
        score = float(row.get("hybrid_anomaly_score", 0.0))
        severity = str(row.get("anomaly_severity", "Medium"))
        records.append(
            Anomaly(
                timestamp=ts,
                service=str(row["service"]),
                actual_cost=float(row.get("actual_cost", row.get("daily_cost", 0.0))),
                expected_cost=float(row.get("expected_cost", 0.0)),
                anomaly_score=score,
                severity=severity,
                status="open",
            )
        )

    db.bulk_save_objects(records)
    db.commit()
    return len(records)


def ingest_predictions(db: Session) -> int:
    """Ingest test predictions if available."""
    existing_count = db.query(Prediction).count()
    if existing_count > 0:
        return existing_count

    if not TEST_PREDS_PATH.exists():
        return 0

    df = pd.read_csv(TEST_PREDS_PATH)
    records = []
    for _, row in df.iterrows():
        ts = pd.to_datetime(row["timestamp"]).to_pydatetime()
        records.append(
            Prediction(
                timestamp=ts,
                predicted_cost=float(row["predicted_cost"]),
                actual_cost=float(row["actual_cost"]) if "actual_cost" in row else None,
                prediction_error=float(row["error"]) if "error" in row else None,
            )
        )

    db.bulk_save_objects(records)
    db.commit()
    return len(records)


def record_model_run(db: Session) -> int:
    """Record current model run metadata."""
    existing_count = db.query(ModelRun).count()
    if existing_count > 0:
        return existing_count

    if not METADATA_PATH.exists():
        return 0

    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        meta = json.load(f)

    run = ModelRun(
        model_name=meta.get("forecasting_model", "XGBoost"),
        version=meta.get("model_version", "2.0.0"),
        training_date=date.today(),
        metrics=meta.get("forecasting_metrics", {}),
    )
    db.add(run)
    db.commit()
    return 1


def run_pipeline():
    """Run full ingestion pipeline."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        cost_count = validate_and_ingest_costs(db)
        anomaly_count = ingest_anomalies(db)
        pred_count = ingest_predictions(db)
        runs_count = record_model_run(db)
        print(f"Pipeline complete: {cost_count} costs, {anomaly_count} anomalies, {pred_count} predictions, {runs_count} model runs.")
    finally:
        db.close()


if __name__ == "__main__":
    run_pipeline()
