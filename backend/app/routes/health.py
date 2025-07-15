# backend/app/routes/health.py
from fastapi import APIRouter, status

router = APIRouter(tags=["health"])

@router.get("/health", status_code=status.HTTP_204_NO_CONTENT)
async def health_check() -> None:          # empty 204 body = “OK”
    """
    Lightweight liveness probe.
    Called by load-balancers / orchestrators to verify the service is up.
    """
    return
