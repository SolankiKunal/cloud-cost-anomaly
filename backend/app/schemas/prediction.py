from datetime import datetime

from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    service: str = Field(..., min_length=1)
    region: str = Field(..., min_length=1)
    environment: str = Field(..., min_length=1)
    instance_type: str = Field(..., min_length=1)

    hour: int = Field(..., ge=0, le=23)
    day: int = Field(..., ge=1, le=31)
    day_of_week: int = Field(..., ge=0, le=6)
    week: int = Field(..., ge=1, le=53)
    month: int = Field(..., ge=1, le=12)
    is_weekend: int = Field(..., ge=0, le=1)

    rolling_mean_7: float = Field(..., ge=0)
    rolling_mean_14: float = Field(..., ge=0)
    rolling_std_7: float = Field(..., ge=0)
    previous_day_cost: float = Field(..., ge=0)
    previous_week_cost: float = Field(..., ge=0)
    cost_growth_rate: float

    usage_hours: float = Field(..., ge=0)
    data_transfer_gb: float = Field(..., ge=0)
    storage_gb: float = Field(..., ge=0)
    request_count: float = Field(..., ge=0)
    cpu_utilization: float = Field(..., ge=0, le=100)
    memory_utilization: float = Field(..., ge=0, le=100)


class PredictionResponse(BaseModel):
    predicted_cost: float
    timestamp: datetime