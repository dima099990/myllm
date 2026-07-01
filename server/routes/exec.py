import subprocess
import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

# Роутер для выполнения команд
router = APIRouter(prefix="/api/exec", tags=["exec"])

# Опасные команды, которые блокируются
DANGEROUS_COMMANDS = ["rm -rf", "dd ", "mkfs", "shutdown", "reboot", "halt", "init 0"]

_auth = None


def set_auth(auth):
    global _auth
    _auth = auth


def verify_token(token: str = None):
    if _auth and not _auth.validate_key(token):
        raise HTTPException(status_code=401, detail="Invalid API key")
    return token


class ExecRequest(BaseModel):
    """Модель запроса для выполнения команды."""
    command: str
    token: str
    cwd: str = "."
    timeout: int = 30


class BatchExecRequest(BaseModel):
    """Модель запроса для пакетного выполнения команд."""
    commands: list
    token: str
    cwd: str = "."
    timeout: int = 30


@router.post("/run")
def exec_command(req: ExecRequest):
    """Выполняет shell команду.
    
    Args:
        req: Запрос с командой и параметрами
    """
    verify_token(req.token)

    cmd_lower = req.command.lower()
    for dangerous in DANGEROUS_COMMANDS:
        if dangerous in cmd_lower:
            raise HTTPException(
                status_code=403,
                detail=f"Dangerous command blocked: {dangerous}"
            )

    cwd = os.path.abspath(req.cwd)
    if not os.path.exists(cwd):
        raise HTTPException(status_code=400, detail="Working directory not found")

    try:
        result = subprocess.run(
            req.command,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=req.timeout
        )
        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "error": f"Command timed out after {req.timeout}s"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@router.post("/batch")
def exec_batch(req: BatchExecRequest):
    """Выполняет несколько команд последовательно.
    
    Args:
        req: Запрос со списком команд
    """
    verify_token(req.token)

    results = []
    cwd = os.path.abspath(req.cwd)

    for cmd in req.commands:
        cmd_lower = cmd.lower()
        blocked = False
        for dangerous in DANGEROUS_COMMANDS:
            if dangerous in cmd_lower:
                results.append({"command": cmd, "success": False, "error": f"Blocked: {dangerous}"})
                blocked = True
                break

        if not blocked:
            try:
                result = subprocess.run(
                    cmd,
                    shell=True,
                    cwd=cwd,
                    capture_output=True,
                    text=True,
                    timeout=req.timeout
                )
                results.append({
                    "command": cmd,
                    "success": result.returncode == 0,
                    "stdout": result.stdout,
                    "stderr": result.stderr
                })
            except Exception as e:
                results.append({"command": cmd, "success": False, "error": str(e)})

    return {"results": results}


@router.get("/env")
def get_env(token: str = None):
    """Получает переменные окружения (безопасные)."""
    verify_token(token)
    safe_env = {k: v for k, v in os.environ.items()
                if not any(s in k.lower() for s in ["password", "secret", "key", "token"])}
    return {"env": safe_env}


@router.get("/pwd")
def get_pwd(token: str = None):
    """Получает текущую рабочую директорию."""
    verify_token(token)
    return {"path": os.getcwd()}


@router.get("/processes")
def list_processes(token: str = None):
    """Получает список запущенных процессов."""
    verify_token(token)
    try:
        result = subprocess.run(
            ["ps", "aux", "--sort=-pcpu"],
            capture_output=True,
            text=True,
            timeout=5
        )
        lines = result.stdout.strip().split('\n')[:20]
        return {"processes": lines}
    except Exception as e:
        return {"error": str(e)}
