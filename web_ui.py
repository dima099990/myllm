from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import json
import uvicorn
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))

from src.model.transformer import Transformer
from src.tokenizer.bpe import BPETokenizer
from src.inference.engine import InferenceEngine
from src.agent.tools import ToolRegistry, FileTool, GitTool, WebSearchTool, ShellTool
from src.agent.core import Agent, MemorySystem

app = FastAPI(title="MyLLM Web UI")


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)


manager = ConnectionManager()


def init_agent():
    tokenizer = BPETokenizer()
    model = Transformer(
        vocab_size=32000,
        dim=2048,
        n_layers=16,
        n_heads=16,
        hidden_dim=5632,
        max_seq_len=1000000
    )

    device = "cuda" if __import__('torch').cuda.is_available() else "cpu"
    model = model.to(device)
    model.eval()

    inference_engine = InferenceEngine(model, tokenizer, device)

    tool_registry = ToolRegistry()
    tool_registry.register(FileTool())
    tool_registry.register(GitTool())
    tool_registry.register(WebSearchTool())
    tool_registry.register(ShellTool())

    memory = MemorySystem()
    agent = Agent(inference_engine, tool_registry, memory)

    return agent


agent = init_agent()


@app.get("/")
async def get():
    html_content = """
<!DOCTYPE html>
<html>
<head>
    <title>MyLLM Web UI</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', sans-serif; background: #1a1a2e; color: #eee; }
        .container { max-width: 900px; margin: 0 auto; padding: 20px; }
        .header { text-align: center; padding: 20px; background: #16213e; border-radius: 10px; margin-bottom: 20px; }
        .chat { background: #0f3460; border-radius: 10px; padding: 20px; height: 500px; overflow-y: auto; margin-bottom: 20px; }
        .message { margin: 10px 0; padding: 10px 15px; border-radius: 8px; max-width: 80%; }
        .user { background: #e94560; margin-left: auto; text-align: right; }
        .assistant { background: #533483; }
        .input-container { display: flex; gap: 10px; }
        input { flex: 1; padding: 15px; border: none; border-radius: 8px; background: #16213e; color: #eee; font-size: 16px; }
        button { padding: 15px 30px; border: none; border-radius: 8px; background: #e94560; color: #fff; cursor: pointer; font-size: 16px; }
        button:hover { background: #c73e54; }
        .status { text-align: center; padding: 10px; color: #888; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 MyLLM Assistant</h1>
            <p>Your personal AI coding assistant</p>
        </div>
        <div class="chat" id="chat"></div>
        <div class="input-container">
            <input type="text" id="userInput" placeholder="Type your message..." onkeypress="if(event.key==='Enter')sendMessage()">
            <button onclick="sendMessage()">Send</button>
        </div>
        <div class="status" id="status">Ready</div>
    </div>
    <script>
        const chat = document.getElementById('chat');
        const userInput = document.getElementById('userInput');
        const status = document.getElementById('status');
        let ws;

        function connect() {
            ws = new WebSocket(`ws://${window.location.host}/ws`);
            ws.onmessage = function(event) {
                const data = JSON.parse(event.data);
                if (data.type === 'response') {
                    addMessage(data.content, 'assistant');
                    status.textContent = 'Ready';
                } else if (data.type === 'stream') {
                    updateLastMessage(data.content);
                }
            };
            ws.onclose = function() { setTimeout(connect, 1000); };
        }

        function addMessage(text, sender) {
            const div = document.createElement('div');
            div.className = `message ${sender}`;
            div.textContent = text;
            chat.appendChild(div);
            chat.scrollTop = chat.scrollHeight;
        }

        function updateLastMessage(text) {
            const messages = chat.querySelectorAll('.message');
            if (messages.length > 0) {
                messages[messages.length - 1].textContent = text;
            }
        }

        function sendMessage() {
            const message = userInput.value.trim();
            if (!message) return;
            addMessage(message, 'user');
            userInput.value = '';
            status.textContent = 'Thinking...';
            ws.send(JSON.stringify({ message: message }));
        }

        connect();
    </script>
</body>
</html>
"""
    return HTMLResponse(content=html_content)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)

            await manager.send_message(json.dumps({"type": "stream", "content": "Thinking..."}), websocket)

            response = agent.process_message(message["message"])

            await manager.send_message(json.dumps({"type": "response", "content": response}), websocket)

    except WebSocketDisconnect:
        manager.disconnect(websocket)


@app.get("/api/health")
async def health():
    return {"status": "ok", "model": "loaded"}


@app.get("/api/memory")
async def get_memory():
    notes = agent.memory.get_notes()
    return {
        "notes": [{"content": n.content, "category": n.category} for n in notes],
        "context": agent.memory.context
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
