from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Field

class MetricTypeCreate(BaseModel):
    metric_name: str = Field(..., max_length=40)
    metric_unit: str = Field(..., max_length=10)

class MetricTypeOut(MetricTypeCreate):
    metric_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
