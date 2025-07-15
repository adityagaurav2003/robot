"""
Pydantic schemas for telemetry payloads, summaries, and DB → API responses.

The file contains:

▪ Generic `TelemetryIn` – used for metrics that have no special range limits  
▪ Specialised `BatteryIn`  (0 – 100 %)  
▪ Specialised `TemperatureIn` (0 – 80 °C)  
▪ `TelemetryOut` – ORM model → API response  
▪ `MetricSummary` – aggregation object returned by /summary/ route
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, UUID4, conint, confloat

# ──────────────────────────── request bodies ────────────────────────────
class TelemetryIn(BaseModel):
    """
    Generic telemetry payload.  
    Extend this class when a metric needs extra validation.
    """

    metric_id: UUID4
    value: str                      # fallback: store as-is in DB


class BatteryIn(TelemetryIn):
    """
    Battery percentage reading – constrained to 0-100 %.
    """

    value: conint(ge=0, le=100)     # type: ignore[assignment]


class TemperatureIn(TelemetryIn):
    """
    Temperature reading – constrained to 0-80 °C.
    """

    value: confloat(ge=0, le=80)    # type: ignore[assignment]


# ──────────────────────────── response models ───────────────────────────
class TelemetryOut(TelemetryIn):
    """
    Telemetry row as returned by the API after insert / in history list.
    """

    data_id: UUID
    recorded_at: datetime

    model_config = ConfigDict(from_attributes=True)  # ORM → Pydantic


class MetricSummary(BaseModel):
    """
    Aggregated stats per metric for /metrics/{device_id}/summary/ route.
    """

    metric_id: UUID
    metric_name: str
    metric_unit: str
    min: float
    max: float
    avg: float
    last: float
    last_timestamp: datetime
