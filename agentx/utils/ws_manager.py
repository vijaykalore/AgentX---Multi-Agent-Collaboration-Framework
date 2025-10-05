from typing import List
from fastapi import WebSocket
import asyncio


class WebSocketManager:
    def __init__(self):
        self.connections: List[WebSocket] = []
        self._lock = asyncio.Lock()

    async def connect(self, ws: WebSocket):
        await ws.accept()
        async with self._lock:
            self.connections.append(ws)

    async def disconnect(self, ws: WebSocket):
        async with self._lock:
            if ws in self.connections:
                self.connections.remove(ws)

    async def broadcast_json(self, data):
        stale = []
        for ws in list(self.connections):
            try:
                await ws.send_json(data)
            except Exception:
                stale.append(ws)
        for s in stale:
            await self.disconnect(s)

ws_manager = WebSocketManager()
