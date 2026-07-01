import requests
import json
import os
from typing import Optional, Generator


class MyLLMClient:
    """Клиент для подключения к MyLLM серверу."""
    
    def __init__(self, server_url: str, api_key: str):
        """Инициализация клиента.
        
        Args:
            server_url: URL сервера
            api_key: API ключ для аутентификации
        """
        self.server_url = server_url.rstrip("/")
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Bearer {api_key}"})

    def _url(self, path: str) -> str:
        """Формирует полный URL."""
        return f"{self.server_url}{path}"

    def _params(self, **kwargs) -> dict:
        """Формирует параметры запроса с API ключом."""
        params = {k: v for k, v in kwargs.items() if v is not None}
        params["token"] = self.api_key
        return params

    def validate(self) -> bool:
        """Проверяет валидность API ключа."""
        resp = self.session.get(self._url("/api/auth/validate"), params=self._params())
        return resp.json().get("valid", False)

    def chat(self, message: str) -> str:
        """Отправляет сообщение и получает ответ.
        
        Args:
            message: Сообщение для отправки
            
        Returns:
            Ответ от ассистента
        """
        import websocket
        import ssl

        ws_url = self.server_url.replace("http", "ws") + f"/ws?token={self.api_key}"

        ws = websocket.create_connection(ws_url)
        ws.send(json.dumps({"type": "chat", "content": message}))

        response = ""
        while True:
            data = ws.recv()
            msg = json.loads(data)

            if msg["type"] == "response":
                response = msg["content"]
                break
            elif msg["type"] == "stream":
                response = msg["content"]

        ws.close()
        return response

    def chat_stream(self, message: str) -> Generator[str, None, None]:
        """Отправляет сообщение и получает ответ по частям (streaming).
        
        Args:
            message: Сообщение для отправки
            
        Yields:
            Фрагменты ответа
        """
        import websocket

        ws_url = self.server_url.replace("http", "ws") + f"/ws?token={self.api_key}"
        ws = websocket.create_connection(ws_url)
        ws.send(json.dumps({"type": "chat", "content": message}))

        while True:
            data = ws.recv()
            msg = json.loads(data)

            if msg["type"] == "response":
                yield msg["content"]
                break
            elif msg["type"] == "stream":
                yield msg["content"]

        ws.close()

    def get_file_tree(self, path: str = ".", depth: int = 3) -> dict:
        """Получает дерево файлов.
        
        Args:
            path: Путь к директории
            depth: Максимальная глубина
            
        Returns:
            Дерево файлов
        """
        resp = self.session.get(
            self._url("/api/files/tree"),
            params=self._params(path=path, depth=depth)
        )
        return resp.json()

    def read_file(self, path: str) -> str:
        """Читает файл.
        
        Args:
            path: Путь к файлу
            
        Returns:
            Содержимое файла
        """
        resp = self.session.get(
            self._url("/api/files/read"),
            params=self._params(path=path)
        )
        return resp.json().get("content", "")

    def write_file(self, path: str, content: str) -> bool:
        """Записывает файл.
        
        Args:
            path: Путь к файлу
            content: Содержимое
            
        Returns:
            True если успешно
        """
        resp = self.session.post(
            self._url("/api/files/write"),
            json={"path": path, "content": content, "token": self.api_key}
        )
        return resp.json().get("success", False)

    def edit_file(self, path: str, old_text: str, new_text: str) -> bool:
        """Редактирует файл (поиск и замена).
        
        Args:
            path: Путь к файлу
            old_text: Старый текст
            new_text: Новый текст
            
        Returns:
            True если успешно
        """
        resp = self.session.post(
            self._url("/api/files/edit"),
            json={
                "path": path,
                "old_text": old_text,
                "new_text": new_text,
                "token": self.api_key
            }
        )
        return resp.json().get("success", False)

    def git_status(self) -> dict:
        """Получает статус git."""
        resp = self.session.get(
            self._url("/api/git/status"),
            params=self._params()
        )
        return resp.json()

    def git_diff(self) -> str:
        """Получает дифф изменений."""
        resp = self.session.get(
            self._url("/api/git/diff"),
            params=self._params()
        )
        return resp.json().get("stdout", "")

    def git_commit(self, message: str) -> dict:
        """Создаёт коммит.
        
        Args:
            message: Сообщение коммита
        """
        resp = self.session.post(
            self._url("/api/git/commit"),
            json={"message": message, "token": self.api_key}
        )
        return resp.json()

    def git_push(self) -> dict:
        """Пушит изменения."""
        resp = self.session.post(
            self._url("/api/git/push"),
            json={"token": self.api_key}
        )
        return resp.json()

    def git_pull(self) -> dict:
        """Тянет изменения."""
        resp = self.session.post(
            self._url("/api/git/pull"),
            json={"token": self.api_key}
        )
        return resp.json()

    def exec_command(self, command: str, cwd: str = ".") -> dict:
        """Выполняет команду.
        
        Args:
            command: Команда для выполнения
            cwd: Рабочая директория
        """
        resp = self.session.post(
            self._url("/api/exec/run"),
            json={"command": command, "token": self.api_key, "cwd": cwd}
        )
        return resp.json()

    def search_files(self, path: str, pattern: str) -> list:
        """Ищет файлы по имени.
        
        Args:
            path: Директория для поиска
            pattern: Паттерн поиска
        """
        resp = self.session.get(
            self._url("/api/files/search"),
            params=self._params(path=path, pattern=pattern)
        )
        return resp.json().get("results", [])
