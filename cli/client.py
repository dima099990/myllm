import requests
import json
import os
from typing import Optional, Generator


class MyLLMClient:
    def __init__(self, server_url: str, api_key: str):
        self.server_url = server_url.rstrip("/")
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Bearer {api_key}"})

    def _url(self, path: str) -> str:
        return f"{self.server_url}{path}"

    def _params(self, **kwargs) -> dict:
        params = {k: v for k, v in kwargs.items() if v is not None}
        params["token"] = self.api_key
        return params

    def validate(self) -> bool:
        resp = self.session.get(self._url("/api/auth/validate"), params=self._params())
        return resp.json().get("valid", False)

    def chat(self, message: str) -> str:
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
        resp = self.session.get(
            self._url("/api/files/tree"),
            params=self._params(path=path, depth=depth)
        )
        return resp.json()

    def read_file(self, path: str) -> str:
        resp = self.session.get(
            self._url("/api/files/read"),
            params=self._params(path=path)
        )
        return resp.json().get("content", "")

    def write_file(self, path: str, content: str) -> bool:
        resp = self.session.post(
            self._url("/api/files/write"),
            json={"path": path, "content": content, "token": self.api_key}
        )
        return resp.json().get("success", False)

    def edit_file(self, path: str, old_text: str, new_text: str) -> bool:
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
        resp = self.session.get(
            self._url("/api/git/status"),
            params=self._params()
        )
        return resp.json()

    def git_diff(self) -> str:
        resp = self.session.get(
            self._url("/api/git/diff"),
            params=self._params()
        )
        return resp.json().get("stdout", "")

    def git_commit(self, message: str) -> dict:
        resp = self.session.post(
            self._url("/api/git/commit"),
            json={"message": message, "token": self.api_key}
        )
        return resp.json()

    def git_push(self) -> dict:
        resp = self.session.post(
            self._url("/api/git/push"),
            json={"token": self.api_key}
        )
        return resp.json()

    def git_pull(self) -> dict:
        resp = self.session.post(
            self._url("/api/git/pull"),
            json={"token": self.api_key}
        )
        return resp.json()

    def exec_command(self, command: str, cwd: str = ".") -> dict:
        resp = self.session.post(
            self._url("/api/exec/run"),
            json={"command": command, "token": self.api_key, "cwd": cwd}
        )
        return resp.json()

    def search_files(self, path: str, pattern: str) -> list:
        resp = self.session.get(
            self._url("/api/files/search"),
            params=self._params(path=path, pattern=pattern)
        )
        return resp.json().get("results", [])
