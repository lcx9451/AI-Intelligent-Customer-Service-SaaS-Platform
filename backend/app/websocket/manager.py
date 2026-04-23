"""WebSocket 连接管理器。

管理实时 WebSocket 连接：
- 连接/断开管理
- 消息广播
- 会话分组
- 心跳保活
"""

import asyncio
import json
from typing import Dict, Set

from fastapi import WebSocket

from app.core.logging import get_logger
logger = get_logger()


class ConnectionManager:
    """Manages WebSocket connections for session real-time messaging."""

    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        self.connection_info: Dict[WebSocket, dict] = {}

    async def connect(self, websocket: WebSocket, session_id: str, user_id: str = ""):
        await websocket.accept()
        if session_id not in self.active_connections:
            self.active_connections[session_id] = set()
        self.active_connections[session_id].add(websocket)
        self.connection_info[websocket] = {
            "session_id": session_id,
            "user_id": user_id,
            "connected_at": asyncio.get_event_loop().time(),
        }
        logger.info("WebSocket connected: session=%s, user=%s", session_id, user_id)

    def disconnect(self, websocket: WebSocket):
        info = self.connection_info.pop(websocket, {})
        session_id = info.get("session_id", "")
        if session_id in self.active_connections:
            self.active_connections[session_id].discard(websocket)
            if not self.active_connections[session_id]:
                del self.active_connections[session_id]
        logger.info("WebSocket disconnected: session=%s, user=%s", session_id, info.get("user_id", ""))

    async def send_personal_message(self, websocket: WebSocket, message: dict):
        await websocket.send_text(json.dumps(message))

    async def broadcast_to_session(self, session_id: str, message: dict, exclude: WebSocket = None):
        if session_id in self.active_connections:
            disconnected = set()
            for connection in self.active_connections[session_id]:
                if connection != exclude:
                    try:
                        await connection.send_text(json.dumps(message))
                    except Exception:
                        disconnected.add(connection)
            for conn in disconnected:
                self.disconnect(conn)

    async def send_with_retry(self, websocket: WebSocket, message: dict, max_retries: int = 3):
        for attempt in range(max_retries):
            try:
                await websocket.send_text(json.dumps(message))
                return True
            except Exception:
                if attempt < max_retries - 1:
                    await asyncio.sleep(0.5 * (2 ** attempt))
        return False


connection_manager = ConnectionManager()
