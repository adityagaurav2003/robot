from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, Float, cast
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.session import get_db
from ..models.metric import TelemetryMetric
from ..models.telemetry import TelemetryData
from ..schemas.metric import MetricTypeCreate, MetricTypeOut
from ..schemas.telemetry import (
    TelemetryIn,
    BatteryIn,
    TemperatureIn,
    TelemetryOut,
    MetricSummary,
)

router = APIRouter(prefix="/metrics", tags=["metrics"])

# ────────────────────────── metric-type endpoints ─────────────────────────
@router.post(
    "/types/",
    response_model=MetricTypeOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_metric_type(
    payload: MetricTypeCreate,
    db: AsyncSession = Depends(get_db),
):
    metric = TelemetryMetric(**payload.model_dump())
    db.add(metric)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(400, "metric_name already exists")
    await db.refresh(metric)
    return metric


@router.get("/types/", response_model=list[MetricTypeOut])
async def list_metric_types(db: AsyncSession = Depends(get_db)):
    res = await db.execute(
        select(TelemetryMetric).order_by(TelemetryMetric.created_at)
    )
    return res.scalars().all()


# ──────────────────────── telemetry-data endpoints ───────────────────────
@router.post(
    "/{device_id}/data/",
    response_model=TelemetryOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_data_point(
    device_id: UUID,
    payload: TelemetryIn,             # initial coarse validation
    db: AsyncSession = Depends(get_db),
):
    # 1️⃣  ensure the metric exists
    metric = await db.get(TelemetryMetric, payload.metric_id)
    if not metric:
        raise HTTPException(404, "metric_id not found")

    # 2️⃣  re-validate according to metric type
    try:
        if metric.metric_name == "battery":
            payload = BatteryIn.model_validate(payload)
        elif metric.metric_name == "temperature":
            payload = TemperatureIn.model_validate(payload)
        else:
            payload = TelemetryIn.model_validate(payload)
    except Exception as err:
        raise HTTPException(422, str(err))

    # 3️⃣  insert the row
    data = TelemetryData(device_id=device_id, **payload.model_dump())
    db.add(data)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(400, "device_id or metric_id not found")
    await db.refresh(data)
    return data


@router.get("/{device_id}/data/", response_model=list[TelemetryOut])
async def list_data(
    device_id: UUID,
    db: AsyncSession = Depends(get_db),
    limit: int = Query(100, ge=1, le=1000),
):
    stmt = (
        select(TelemetryData)
        .where(TelemetryData.device_id == device_id)
        .order_by(TelemetryData.recorded_at.desc())
        .limit(limit)
    )
    res = await db.execute(stmt)
    return res.scalars().all()


# ───────────────────────────── summary endpoint ──────────────────────────
@router.get("/{device_id}/summary/", response_model=list[MetricSummary])
async def metric_summary(device_id: UUID, db: AsyncSession = Depends(get_db)):
    td, tm = TelemetryData, TelemetryMetric

    # latest value per metric (DISTINCT ON trick)
    sub_last = (
        select(
            td.metric_id,
            td.value.label("last"),
            td.recorded_at.label("last_timestamp"),
        )
        .where(td.device_id == device_id)
        .order_by(td.metric_id, td.recorded_at.desc())
        .distinct(td.metric_id)
        .subquery()
    )

    stmt = (
        select(
            td.metric_id,
            tm.metric_name,
            tm.metric_unit,
            func.min(cast(td.value, Float)).label("min"),
            func.max(cast(td.value, Float)).label("max"),
            func.avg(cast(td.value, Float)).label("avg"),
            sub_last.c.last,
            sub_last.c.last_timestamp,
        )
        .join(tm, tm.metric_id == td.metric_id)
        .join(sub_last, sub_last.c.metric_id == td.metric_id)
        .where(td.device_id == device_id)
        .group_by(
            td.metric_id,
            tm.metric_name,
            tm.metric_unit,
            sub_last.c.last,
            sub_last.c.last_timestamp,
        )
    )

    rows = (await db.execute(stmt)).all()
    if not rows:
        raise HTTPException(404, "no data for this device")

    return [
        MetricSummary(
            metric_id=r.metric_id,
            metric_name=r.metric_name,
            metric_unit=r.metric_unit,
            min=r.min,
            max=r.max,
            avg=r.avg,
            last=r.last,
            last_timestamp=r.last_timestamp,
        )
        for r in rows
    ]
