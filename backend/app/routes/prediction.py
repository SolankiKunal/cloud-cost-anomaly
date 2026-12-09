from datetime import datetime, timezone

import pandas as pd
from fastapi import APIRouter, HTTPException

from app.schemas.prediction import (
    PredictionRequest,
    PredictionResponse,
)
from app.services.ml_service import ml_service

router = APIRouter(
    tags=["Prediction"]
)


@router.post(
    "/predict",
    response_model=PredictionResponse
)
def predict_cost(
    request: PredictionRequest,
):
    try:
        data = pd.DataFrame([{
            "hour": request.hour,
            "day": request.day,
            "day_of_week": request.day_of_week,
            "week": request.week,
            "month": request.month,
            "is_weekend": request.is_weekend,

            "rolling_mean_7": request.rolling_mean_7,
            "rolling_mean_14": request.rolling_mean_14,
            "rolling_std_7": request.rolling_std_7,
            "previous_day_cost": request.previous_day_cost,
            "previous_week_cost": request.previous_week_cost,
            "cost_growth_rate": request.cost_growth_rate,

            "usage_hours": request.usage_hours,
            "data_transfer_gb": request.data_transfer_gb,
            "storage_gb": request.storage_gb,
            "request_count": request.request_count,
            "cpu_utilization": request.cpu_utilization,
            "memory_utilization": request.memory_utilization,

            "service": request.service,
            "region": request.region,
            "environment": request.environment,
            "instance_type": request.instance_type,
        }])

        predicted_cost = ml_service.predict_cost(data)

        return PredictionResponse(
            predicted_cost=predicted_cost,
            timestamp=datetime.now(timezone.utc),
        )


    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(exc)}"
        ) from exc