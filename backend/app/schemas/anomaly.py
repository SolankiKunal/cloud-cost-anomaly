from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AnomalyResponse(BaseModel):
    id: int
    timestamp: datetime
    service: str
    actual_cost: float
    expected_cost: float
    anomaly_score: float
    severity: str
    status: str

    model_config = ConfigDict(from_attributes=True)


class AnomalyDetectionRequest(BaseModel):
    timestamp: datetime
    service: str

    daily_cost: float = Field(..., ge=0)
    rolling_mean_7: float = Field(..., ge=0)
    rolling_mean_14: float = Field(..., ge=0)
    rolling_std_7: float = Field(..., ge=0)
    previous_day_cost: float = Field(..., ge=0)
    previous_week_cost: float = Field(..., ge=0)

    usage_hours: float = Field(..., ge=0)
    data_transfer_gb: float = Field(..., ge=0)
    storage_gb: float = Field(..., ge=0)
    request_count: float = Field(..., ge=0)
    cpu_utilization: float = Field(..., ge=0, le=100)
    memory_utilization: float = Field(..., ge=0, le=100)