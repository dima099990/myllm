import secrets
import json
import os
from typing import Optional


class AuthManager:
    """Менеджер API ключей для аутентификации клиентов."""
    def __init__(self, config_dir: str = "~/.myllm"):
        """Инициализация менеджера авторизации.
        
        Args:
            config_dir: Директория для хранения конфигурации
        """
        self.config_dir = os.path.expanduser(config_dir)
        self.config_file = os.path.join(self.config_dir, "server.json")
        self.api_keys: dict = {}
        self._load()

    def _load(self):
        """Загружает API ключи из файла конфигурации."""
        os.makedirs(self.config_dir, exist_ok=True)
        if os.path.exists(self.config_file):
            with open(self.config_file, "r") as f:
                data = json.load(f)
                self.api_keys = data.get("api_keys", {})

    def _save(self):
        """Сохраняет API ключи в файл конфигурации."""
        with open(self.config_file, "w") as f:
            json.dump({"api_keys": self.api_keys}, f, indent=2)

    def generate_key(self, name: str = "default") -> str:
        """Генерирует новый API ключ.
        
        Args:
            name: Имя/описание ключа
            
        Returns:
            Новый API ключ
        """
        key = f"sk-{secrets.token_hex(32)}"
        self.api_keys[key] = {"name": name, "active": True}
        self._save()
        return key

    def validate_key(self, key: str) -> bool:
        """Проверяет валидность API ключа.
        
        Args:
            key: API ключ для проверки
            
        Returns:
            True если ключ валиден
        """
        return key in self.api_keys and self.api_keys[key].get("active", False)

    def revoke_key(self, key: str) -> bool:
        """Отзывает API ключ (делает его неактивным).
        
        Args:
            key: API ключ для отзыва
            
        Returns:
            True если ключ был отозван
        """
        if key in self.api_keys:
            self.api_keys[key]["active"] = False
            self._save()
            return True
        return False

    def list_keys(self) -> list:
        """Возвращает список всех API ключей (маскированных).
        
        Returns:
            Список ключей с маскированными значениями
        """
        return [{"key": k[:10] + "...", "name": v["name"], "active": v["active"]}
                for k, v in self.api_keys.items()]

    def get_or_create_key(self) -> str:
        """Возвращает активный ключ или создаёт новый.
        
        Returns:
            Активный API ключ
        """
        if self.api_keys:
            for key, info in self.api_keys.items():
                if info.get("active", False):
                    return key
        return self.generate_key("default")
