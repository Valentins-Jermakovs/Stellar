import asyncio

import psutil

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect, status

from app.routers.dependencies import jwt_manager
from app.schemas.metrics import SystemMetricsResponse


router = APIRouter(
    prefix="/metrics",
    tags=["Metrics"],
)


@router.websocket("/ws/stats")
async def metrics_websocket(
    websocket: WebSocket,
    token: str | None = Query(default=None),
):
    if token is None:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    try:
        payload = jwt_manager.validate_access_token(token)

        if "admin" not in payload.get("roles", []):
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return

    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await websocket.accept()

    process = psutil.Process()

    try:
        while True:
            memory = process.memory_info()

            data: SystemMetricsResponse = {
                "cpu_percent": process.cpu_percent(),
                "memory_percent": round(process.memory_percent(), 2),
                "memory_used_mb": round(memory.rss / (1024 ** 2)),
            }

            await websocket.send_json(data)
            await asyncio.sleep(1)

    except WebSocketDisconnect:
        pass