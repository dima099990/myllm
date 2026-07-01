import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from server.auth import AuthManager
from server.routes import files, git, exec as exec_route, ws

# Создаём FastAPI приложение
app = FastAPI(title="MyLLM Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Инициализация менеджера авторизации
auth = AuthManager()
api_key = auth.get_or_create_key()

# Подключаем роутеры
app.include_router(files.router)
app.include_router(git.router)
app.include_router(exec_route.router)
app.include_router(ws.router)

# Передаём менеджер авторизации в роутеры
files.set_auth(auth)
git.set_auth(auth)
exec_route.set_auth(auth)
ws.set_auth(auth)


@app.on_event("startup")
async def startup():
    """Выводит информацию при запуске сервера."""
    print()
    print("=" * 50)
    print("  MyLLM Server запущен")
    print("=" * 50)
    print()
    print(f"  URL:      http://0.0.0.0:8000")
    print(f"  API Key:  {api_key}")
    print()
    print("  Подключайтесь с клиента:")
    print(f"  myllm connect http://<YOUR_IP>:8000")
    print()
    print("=" * 50)
    print()


@app.get("/")
def root():
    """Корневой эндпоинт с информацией о сервере."""
    return {
        "name": "MyLLM Server",
        "version": "1.0.0",
        "endpoints": {
            "chat": "/ws?token=<api_key>",
            "files": "/api/files/tree?token=<api_key>",
            "git": "/api/git/status?token=<api_key>",
            "exec": "/api/exec/run?token=<api_key>"
        }
    }


@app.get("/api/health")
def health():
    """Проверка работоспособности сервера."""
    return {"status": "ok", "auth": "enabled"}


@app.get("/api/auth/validate")
def validate_auth(token: str = None):
    """Проверяет валидность API ключа."""
    if auth.validate_key(token):
        return {"valid": True}
    return {"valid": False}


@app.post("/api/auth/generate")
def generate_key(name: str = "new_client"):
    """Генерирует новый API ключ."""
    new_key = auth.generate_key(name)
    return {"key": new_key, "message": "Key generated. Save it!"}


@app.get("/api/auth/list")
def list_keys():
    """Возвращает список всех API ключей."""
    return {"keys": auth.list_keys()}


def start_server(host: str = "0.0.0.0", port: int = 8000):
    """Запускает сервер.
    
    Args:
        host: Адрес для прослушивания
        port: Порт для прослушивания
    """
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="MyLLM Server")
    parser.add_argument("--host", default="0.0.0.0", help="Адрес для прослушивания")
    parser.add_argument("--port", type=int, default=8000, help="Порт для прослушивания")
    parser.add_argument("--generate-key", action="store_true", help="Сгенерировать новый API ключ")

    args = parser.parse_args()

    if args.generate_key:
        new_key = auth.generate_key("manual")
        print(f"Новый API ключ: {new_key}")
    else:
        start_server(args.host, args.port)
