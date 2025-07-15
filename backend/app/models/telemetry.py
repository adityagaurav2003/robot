import uuid, datetime as dt
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from .base import Base        

class TelemetryData(Base):
    __tablename__ = "telemetry_data"

    data_id     = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_id   = Column(UUID(as_uuid=True), ForeignKey("robot_device.device_id"))
    metric_id   = Column(UUID(as_uuid=True), ForeignKey("telemetry_metric.metric_id"))
    value       = Column(String, nullable=False)
    recorded_at = Column(DateTime, default=dt.datetime.utcnow, index=True)
