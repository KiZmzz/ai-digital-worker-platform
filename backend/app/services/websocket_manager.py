from __future__ import annotations

import json
from collections import defaultdict
from typing import Any

from fastapi import WebSocket


class WebSocketManager:
    def __init__(self) -> None:
        self._connections: dict[str, set[WebSocket]] = defaultdict(set)

    async def connect(self, run_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections[run_id].add(websocket)

    def disconnect(self, run_id: str, websocket: WebSocket) -> None:
        self._connections[run_id].discard(websocket)

    async def broadcast(self, run_id: str, event: dict[str, Any]) -> None:
        stale: list[WebSocket] = []
        payload = json.dumps(event, ensure_ascii=False, default=str)
        for websocket in self._connections.get(run_id, set()):
            try:
                await websocket.send_text(payload)
            except RuntimeError:
                stale.append(websocket)
        for websocket in stale:
            self.disconnect(run_id, websocket)


websocket_manager = WebSocketManager()

