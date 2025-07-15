"""
Main FastAPI application for the ORo-Telemetry platform.

Includes
• CORS middleware (open to all origins for demo purposes)
• Routers: devices, metrics, websocket, health
• Static mount that serves the dashboard files in  <project-root>/frontend/
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .routes import devices, metrics, websocket, health   # ← added health

app = FastAPI(title="ORo Telemetry API")

# ── CORS ──────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # tighten in production
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────
app.include_router(devices.router)
app.include_router(metrics.router)
app.include_router(websocket.router)
app.include_router(health.router)  # ← liveness probe

# ── Static files (dashboard) ──────────────────────────────────────────
BASE_DIR      = Path(__file__).resolve().parents[2]       # project root
FRONTEND_DIR  = BASE_DIR / "frontend"                     # <root>/frontend

app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR), html=True),
    name="static",
)
