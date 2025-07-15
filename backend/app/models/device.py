# backend/app/models/device.py
import uuid, datetime as dt
from sqlalchemy import Column, String, DateTime
from sqlalchemy.dialects.postgresql import UUID
from .base import Base

class RobotDevice(Base):
    __tablename__ = "robot_device"
    device_id   = Column(UUID(as_uuid=True), primary_key=True,
                          default=uuid.uuid4)
    device_name = Column(String, nullable=False, unique=True)
    model       = Column(String, nullable=False)
    created_at  = Column(DateTime, default=dt.datetime.utcnow)
