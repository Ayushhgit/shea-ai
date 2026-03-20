"""
SHEA — FastAPI entry point.
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from utils.ws_manager import ws_manager

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
logger = logging.getLogger("shea")


# ── Lifespan (replaces deprecated on_event) ──────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("SHEA backend starting")
    yield
    logger.info("SHEA backend shutting down")


app = FastAPI(
    title="SHEA — Self-Healing Enterprise Agent",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routes (imported AFTER app creation to avoid circular deps) ──────
from api.routes import router as api_router  # noqa: E402

app.include_router(api_router)


# ── WebSocket endpoint ───────────────────────────────────────────────
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
