import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Optional

# Роутер для WebSocket чата
router = APIRouter()

_auth = None
_agent = None


def set_auth(auth):
    global _auth
    _auth = auth


def set_agent(agent):
    global _agent
    _agent = agent


class ConnectionManager:
    """Менеджер активных WebSocket подключений."""
    
    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        """Подключает нового клиента."""
        await websocket.accept()
        self.active_connections[client_id] = websocket

    def disconnect(self, client_id: str):
        """Отключает клиента."""
        if client_id in self.active_connections:
            del self.active_connections[client_id]

    async def send_message(self, message: str, client_id: str):
        """Отправляет сообщение конкретному клиенту."""
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_text(message)

    async def broadcast(self, message: str):
        """Отправляет сообщение всем подключённым клиентам."""
        for connection in self.active_connections.values():
            await connection.send_text(message)


manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, token: str = None):
    """WebSocket эндпоинт для чата в реальном времени.
    
    Подключение: ws://host/ws?token=<api_key>
    """
    if _auth and not _auth.validate_key(token):
        await websocket.close(code=4001, reason="Invalid API key")
        return

    client_id = f"{websocket.client.host}:{websocket.client.port}"
    await manager.connect(websocket, client_id)

    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)

            msg_type = message.get("type", "chat")

            if msg_type == "chat":
                content = message.get("content", "")
                await manager.send_message(
                    json.dumps({"type": "status", "content": "Thinking..."}),
                    client_id
                )

                if _agent:
                    for chunk in _agent.process_message_stream(content):
                        await manager.send_message(
                            json.dumps({"type": "stream", "content": chunk}),
                            client_id
                        )

                    full_response = _agent.process_message(content)
                    await manager.send_message(
                        json.dumps({"type": "response", "content": full_response}),
                        client_id
                    )
                else:
                    await manager.send_message(
                        json.dumps({"type": "response", "content": "Agent not initialized"}),
                        client_id
                    )

            elif msg_type == "ping":
                await manager.send_message(
                    json.dumps({"type": "pong"}),
                    client_id
                )

            elif msg_type == "status":
                await manager.send_message(
                    json.dumps({
                        "type": "status",
                        "content": {
                            "connected": True,
                            "client_id": client_id,
                            "model_loaded": _agent is not None
                        }
                    }),
                    client_id
                )

    except WebSocketDisconnect:
        manager.disconnect(client_id)
    except Exception as e:
        manager.disconnect(client_id)
