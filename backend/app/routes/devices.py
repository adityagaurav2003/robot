from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.session import get_db
from ..models.device import RobotDevice
from ..schemas.device import DeviceCreate, DeviceOut

router = APIRouter(prefix="/devices", tags=["devices"])


@router.post("/", response_model=DeviceOut, status_code=status.HTTP_201_CREATED)
async def create_device(payload: DeviceCreate, db: AsyncSession = Depends(get_db)):
    device = RobotDevice(**payload.dict())
    db.add(device)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(400, "device_name already exists")
    await db.refresh(device)
    return device


@router.get("/", response_model=list[DeviceOut])
async def list_devices(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(RobotDevice).order_by(RobotDevice.created_at))
    return result.scalars().all()


@router.get("/{device_id}", response_model=DeviceOut)
async def get_device(device_id: UUID, db: AsyncSession = Depends(get_db)):
    device = await db.get(RobotDevice, device_id)
    if not device:
        raise HTTPException(404, "device not found")
    return device


@router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_device(device_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(delete(RobotDevice).where(RobotDevice.device_id == device_id))
    if result.rowcount == 0:
        raise HTTPException(404, "device not found")
    await db.commit()
