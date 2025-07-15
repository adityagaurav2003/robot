from .devices import router as devices_router
from .metrics import router as metrics_router
from .websocket import router as websocket_router

__all__ = [
    "devices_router",
    "metrics_router",
    "websocket_router",
]
