<p align="center">
  <img src="https://img.shields.io/badge/MyLLM-v1.0.0-blue.svg" alt="MyLLM Version">
  <img src="https://img.shields.io/badge/Python-3.9+-green.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License">
  <img src="https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey.svg" alt="Platform">
</p>

<h1 align="center">🚀 MyLLM</h1>

<p align="center">
  <b>Personal AI Coding Assistant</b><br>
  Client/Server architecture - Run LLM on your PC, access from any device
</p>

<p align="center">
  <a href="#quick-start">Quick Start</a> •
  <a href="#features">Features</a> •
  <a href="#installation">Installation</a> •
  <a href="#usage">Usage</a> •
  <a href="#api">API</a> •
  <a href="#architecture">Architecture</a>
</p>

---

## ✨ Features

- 🧠 **Custom LLM** - Transformer-based model trained from scratch
- 💻 **Client/Server** - Run on PC, access from laptop/phone/any device
- 🔐 **API Keys** - Secure authentication
- 📁 **File Operations** - Read, write, edit files remotely
- 🔄 **Git Integration** - Status, diff, commit, push
- 🖥️ **Shell Execution** - Run commands remotely
- 💬 **Real-time Chat** - WebSocket streaming
- 🧠 **Smart Memory** - Persists context between sessions
- 🌐 **Remote Access** - Works over LAN or internet

---

## 🚀 Quick Start

### One-line Install

```bash
curl -fsSL https://raw.githubusercontent.com/dima099990/myllm/main/install.sh | bash
```

### Manual Install

```bash
git clone https://github.com/dima099990/myllm.git
cd myllm
pip install -r requirements.txt
```

---

## 📦 Installation

### Prerequisites

- Python 3.9+
- Git
- pip

### Install

```bash
# Clone the repo
git clone https://github.com/dima099990/myllm.git
cd myllm

# Install dependencies
pip install -r requirements.txt

# Or use the installer script
chmod +x install.sh
./install.sh
```

### Setup Commands (Optional)

```bash
# Add to PATH for global access
export PATH="$HOME/.local/bin:$PATH"

# Or install globally
pip install -e .
```

---

## 💡 Usage

### Server (on your PC)

```bash
# Start the server
python3 server/app.py

# Or if installed globally
myllm-server

# Output:
# ╔══════════════════════════════════════════════╗
# ║  MyLLM Server запущен                       ║
# ║  URL: http://0.0.0.0:8000                   ║
# ║  API Key: sk-abc123xyz...                    ║
# ╚══════════════════════════════════════════════╝
```

### Client (on your laptop)

```bash
# Connect to server
python3 cli/main.py connect http://<SERVER_IP>:8000
# Enter the API key shown on server

# Or if installed globally
myllm connect http://<SERVER_IP>:8000
```

### Start Chatting

```bash
# Interactive chat
myllm chat

# Single message
myllm chat "Create a Python function to sort a list"

# Read a file
myllm read main.py

# Edit a file
myllm edit main.py "old_code" "new_code"

# Browse files
myllm files

# Git operations
myllm git status
myllm git commit "fix: resolve bug"

# Execute commands
myllm run "pytest"
myllm run "ls -la"
```

---

## 🌐 Remote Access

### Local Network (LAN)

```bash
# Find your PC's IP
ip addr show | grep "inet " | grep -v 127.0.0.1

# Connect from laptop
myllm connect http://192.168.1.100:8000
```

### Over Internet (DDNS)

1. **Setup DDNS** (No-IP, DuckDNS, etc.)
2. **Forward port 8000** on your router
3. **Connect**:
   ```bash
   myllm connect https://your-pc.ddns.net:8000
   ```

### Via VPN (Tailscale)

1. Install Tailscale on both devices
2. Connect using Tailscale IP:
   ```bash
   myllm connect http://100.x.x.x:8000
   ```

---

## 📡 API Reference

### Authentication

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/auth/validate` | GET | Validate API key |
| `/api/auth/generate` | POST | Generate new key |
| `/api/auth/list` | GET | List all keys |

### Files

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/files/tree` | GET | Get file tree |
| `/api/files/read` | GET | Read file |
| `/api/files/write` | POST | Write file |
| `/api/files/edit` | POST | Edit file |
| `/api/files/search` | GET | Search files |

### Git

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/git/status` | GET | Git status |
| `/api/git/diff` | GET | Git diff |
| `/api/git/commit` | POST | Git commit |
| `/api/git/push` | POST | Git push |
| `/api/git/pull` | POST | Git pull |

### Execution

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/exec/run` | POST | Execute command |
| `/api/exec/env` | GET | Environment vars |
| `/api/exec/processes` | GET | List processes |

### WebSocket

| Endpoint | Protocol | Description |
|----------|----------|-------------|
| `/ws` | WebSocket | Real-time chat |

---

## 🏗️ Architecture

```
┌──────────────────────────┐          ┌──────────────────────────────┐
│  CLIENT (any device)     │   WSS    │  SERVER (your PC)            │
│                          │◄────────►│                              │
│  myllm connect <url>     │  API Key │  myllm-server                │
│  → Chat                  │          │  → LLM Model (7B)            │
│  → Edit files            │          │  → Inference Engine           │
│  → Git operations        │          │  → File System Access         │
│  → Run commands          │          │  → Git Integration            │
│                          │          │  → Smart Memory               │
└──────────────────────────┘          └──────────────────────────────┘
```

### Components

| Component | Description |
|-----------|-------------|
| `server/` | FastAPI server with REST API and WebSocket |
| `cli/` | Command-line client for terminal access |
| `src/model/` | Transformer model implementation |
| `src/tokenizer/` | BPE tokenizer |
| `src/training/` | Model training pipeline |
| `src/inference/` | Inference engine |
| `src/agent/` | AI agent with tools |
| `src/utils/` | CLI utilities |

---

## 🔧 Configuration

### Server Config

Location: `~/.myllm/server.json`

```json
{
  "api_keys": {
    "sk-abc123...": {"name": "laptop", "active": true}
  }
}
```

### Client Config

Location: `~/.myllm/client.json`

```json
{
  "server_url": "http://192.168.1.100:8000",
  "api_key": "sk-abc123..."
}
```

---

## 🛠️ Development

### Project Structure

```
myllm/
├── server/                 # Server implementation
│   ├── app.py             # FastAPI application
│   ├── auth.py            # API key management
│   └── routes/            # API endpoints
│       ├── files.py       # File operations
│       ├── git.py         # Git integration
│       ├── exec.py        # Command execution
│       └── ws.py          # WebSocket chat
├── cli/                   # CLI client
│   ├── client.py          # HTTP/WebSocket client
│   └── main.py            # CLI commands
├── src/                   # LLM core
│   ├── model/             # Transformer model
│   ├── tokenizer/         # BPE tokenizer
│   ├── training/          # Training pipeline
│   ├── inference/         # Inference engine
│   └── agent/             # AI agent
├── install.sh             # Installer script
├── requirements.txt       # Python dependencies
└── setup.py               # Package setup
```

### Run Tests

```bash
python3 run_tests.py
```

### Train Model

```bash
python3 main.py --train data/training.txt --epochs 1
```

---

## 📜 License

MIT License - see [LICENSE](LICENSE) for details.

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing`)
5. Open a Pull Request

---

## 📧 Contact

- GitHub: [@dima099990](https://github.com/dima099990)
- Repository: [myllm](https://github.com/dima099990/myllm)

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/dima099990">dima099990</a>
</p>
