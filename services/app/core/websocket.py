"""WebSocket manager and helpers."""
from typing import Any

from fastapi import WebSocket, WebSocketDisconnect
from starlette.websockets import WebSocketState

from app.config import get_config
from app.core.logging import get_logger

log = get_logger("websocket")


class ConnectionManager:
    """Manage active WebSocket connections — broadcast, etc."""

    def __init__(self) -> None:
        self._connections: list[WebSocket] = []

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        self._connections.append(ws)
        log.info("ws_connected", total=len(self._connections))

    def disconnect(self, ws: WebSocket) -> None:
        if ws in self._connections:
            self._connections.remove(ws)
        log.info("ws_disconnected", total=len(self._connections))

    async def send_personal(self, ws: WebSocket, data: str | dict[str, Any]) -> None:
        if ws.client_state == WebSocketState.CONNECTED:
            await ws.send_json(data) if isinstance(data, dict) else await ws.send_text(data)

    async def broadcast(self, data: str | dict[str, Any]) -> None:
        dead = []
        for ws in self._connections:
            if ws.client_state == WebSocketState.CONNECTED:
                try:
                    if isinstance(data, dict):
                        await ws.send_json(data)
                    else:
                        await ws.send_text(data)
                except Exception:
                    dead.append(ws)
        for ws in dead:
            self.disconnect(ws)


ws_manager = ConnectionManager()


async def websocket_endpoint(websocket: WebSocket) -> None:
    """Example WebSocket endpoint — override in routers."""
    cfg = get_config()
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            log.debug("ws_message", data=data[:100])
            await ws_manager.send_personal(websocket, {"echo": data})
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
