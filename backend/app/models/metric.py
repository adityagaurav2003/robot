# ── imports ─────────────────────────────────────────────────────────
from uuid import uuid4, UUID                 # ← ADD uuid4 here
from sqlalchemy import Column, String, DateTime, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from .base import Base                       # existing line

# ── model ───────────────────────────────────────────────────────────
class TelemetryMetric(Base):
    __tablename__ = "telemetry_metric"

    metric_id   = Column(PG_UUID(as_uuid=True),
                         primary_key=True,
                         default=uuid4)      # uuid4 now resolved
    metric_name = Column(String(40), unique=True, nullable=False)
    metric_unit = Column(String(10), nullable=False)

    # timestamp column you just added
    created_at  = Column(DateTime(timezone=True),
                         server_default=func.now(),
                         nullable=False)
