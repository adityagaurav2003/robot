from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Field

class DeviceCreate(BaseModel):
    device_name: str = Field(..., max_length=40)
    model: str = Field(..., max_length=40)

class DeviceOut(DeviceCreate):
    device_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True      # allows ORM → Pydantic
