import asyncio
import uuid
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.session import get_db
from ..models.telemetry import TelemetryData

router = APIRouter(prefix="/ws", tags=["WebSocket"])


async def latest_snapshot(db: AsyncSession, device_id: uuid.UUID) -> list[dict]:
   
    td = TelemetryData

    subq = (
        select(
            td.metric_id,
            func.max(td.recorded_at).label("latest_time"),
        )
        .where(td.device_id == device_id)
        .group_by(td.metric_id)
        .subquery()
    )

    stmt = (
        select(td)
        .join(
            subq,
            (td.metric_id == subq.c.metric_id)
            & (td.recorded_at == subq.c.latest_time),
        )
        .where(td.device_id == device_id)
        .order_by(desc(td.recorded_at))
    )

    result = await db.execute(stmt)
    rows = result.scalars().all()

    return [
        {
            "metric_id": str(r.metric_id),
            "value": r.value,
            "recorded_at": r.recorded_at.isoformat(),
        }
        for r in rows
    ]


@router.websocket("/telemetry/{device_id}")
async def stream_telemetry(
    websocket: WebSocket,
    device_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    await websocket.accept()

    try:
        while True:
            await websocket.send_json(await latest_snapshot(db, device_id))
            await asyncio.sleep(2)                      
    except WebSocketDisconnect:
       
        return
    except Exception:
        
        await websocket.close(code=1011)
