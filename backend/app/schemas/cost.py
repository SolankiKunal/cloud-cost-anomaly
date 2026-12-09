from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CostResponse(BaseModel):
    id: int
    timestamp: datetime
    service: str
    region: str
    usage: float
    cost: float

    model_config = ConfigDict(from_attributes=True)


class CostSummary(BaseModel):
    total_cost: float
    average_cost: float
    record_count: int


class ServiceCostSummary(BaseModel):
    service: str
    total_cost: float
    average_cost: float
    record_count: int