import os
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

# Роутер для работы с файлами
router = APIRouter(prefix="/api/files", tags=["files"])

ALLOWED_ROOTS: list = []
_auth = None


def set_auth(auth):
    global _auth
    _auth = auth


def verify_token(token: str = None):
    if _auth and not _auth.validate_key(token):
        raise HTTPException(status_code=401, detail="Invalid API key")
    return token


class WriteRequest(BaseModel):
    """Модель запроса для записи файла."""
    path: str
    content: str
    token: str


class EditRequest(BaseModel):
    """Модель запроса для редактирования файла."""
    path: str
    old_text: str
    new_text: str
    token: str


@router.get("/tree")
def get_tree(path: str = ".", token: str = None, depth: int = 3):
    """Получает дерево файлов.
    
    Args:
        path: Путь к директории
        token: API ключ
        depth: Максимальная глубина вложенности
    """
    verify_token(token)

    path = os.path.abspath(path)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Path not found")

    def build_tree(current_path, current_depth):
        if current_depth > depth:
            return None

        items = []
        try:
            for item in sorted(os.listdir(current_path)):
                if item.startswith('.'):
                    continue
                item_path = os.path.join(current_path, item)
                if os.path.isdir(item_path):
                    items.append({
                        "name": item,
                        "type": "directory",
                        "children": build_tree(item_path, current_depth + 1)
                    })
                else:
                    items.append({
                        "name": item,
                        "type": "file",
                        "size": os.path.getsize(item_path)
                    })
        except PermissionError:
            pass

        return items

    return {"tree": build_tree(path, 0)}


@router.get("/read")
def read_file(path: str, token: str = None):
    """Читает содержимое файла.
    
    Args:
        path: Путь к файлу
        token: API ключ
    """
    verify_token(token)

    path = os.path.abspath(path)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File not found")
    if os.path.isdir(path):
        raise HTTPException(status_code=400, detail="Is a directory")

    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        return {"path": path, "content": content, "size": len(content)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/write")
def write_file(req: WriteRequest):
    """Записывает содержимое в файл.
    
    Args:
        req: Запрос с путём и содержимым
    """
    verify_token(req.token)

    path = os.path.abspath(req.path)
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)

    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(req.content)
        return {"success": True, "path": path, "size": len(req.content)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/edit")
def edit_file(req: EditRequest):
    """Редактирует файл (поиск и замена).
    
    Args:
        req: Запрос с путём, старым и новым текстом
    """
    verify_token(req.token)

    path = os.path.abspath(req.path)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File not found")

    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        if req.old_text not in content:
            raise HTTPException(status_code=400, detail="Text not found in file")

        new_content = content.replace(req.old_text, req.new_text, 1)
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_content)

        return {"success": True, "path": path, "changes": content.count(req.old_text)}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/delete")
def delete_file(path: str, token: str = None):
    """Удаляет файл.
    
    Args:
        path: Путь к файлу
        token: API ключ
    """
    verify_token(token)

    path = os.path.abspath(path)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File not found")

    try:
        if os.path.isdir(path):
            os.rmdir(path)
        else:
            os.remove(path)
        return {"success": True, "path": path}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search")
def search_files(path: str, pattern: str, token: str = None):
    """Ищет файлы по имени.
    
    Args:
        path: Директория для поиска
        pattern: Паттерн для поиска
        token: API ключ
    """
    verify_token(token)

    path = os.path.abspath(path)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Path not found")

    results = []
    for root, dirs, files in os.walk(path):
        for file in files:
            if pattern.lower() in file.lower():
                results.append(os.path.join(root, file))

    return {"results": results[:100]}
