import pandas as pd
from fastapi import APIRouter, HTTPException

from app.schemas.anomaly import (
    AnomalyDetectionRequest,
)
from app.services.ml_service import ml_service

router = APIRouter(
    tags=["Anomaly Detection"]
)


@router.post("/detect-anomaly")
def detect_anomaly(
    request: AnomalyDetectionRequest,
):
    try:
        data = pd.DataFrame([{
            "daily_cost": request.daily_cost,
            "rolling_mean_7": request.rolling_mean_7,
            "rolling_mean_14": request.rolling_mean_14,
            "rolling_std_7": request.rolling_std_7,
            "previous_day_cost": request.previous_day_cost,
            "previous_week_cost": request.previous_week_cost,
            "usage_hours": request.usage_hours,
            "data_transfer_gb": request.data_transfer_gb,
            "storage_gb": request.storage_gb,
            "request_count": request.request_count,
            "cpu_utilization": request.cpu_utilization,
            "memory_utilization": request.memory_utilization,
        }])

        result = ml_service.detect_anomaly(data)

        return {
            "timestamp": request.timestamp,
            "service": request.service,
            "is_anomaly": result["is_anomaly"],
            "anomaly_score": result["anomaly_score"],
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Anomaly detection failed: {str(exc)}"
        ) from exc