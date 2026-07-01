import subprocess
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/api/git", tags=["git"])

_auth = None


def set_auth(auth):
    global _auth
    _auth = auth


def verify_token(token: str = None):
    if _auth and not _auth.validate_key(token):
        raise HTTPException(status_code=401, detail="Invalid API key")
    return token


def run_git(args: list, cwd: str = ".") -> dict:
    try:
        result = subprocess.run(
            ["git"] + args,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=30
        )
        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "error": "Command timed out"}
    except Exception as e:
        return {"success": False, "error": str(e)}


class CommitRequest(BaseModel):
    message: str
    token: str
    cwd: str = "."


class PushRequest(BaseModel):
    token: str
    cwd: str = "."
    remote: str = "origin"
    branch: str = "main"


class CheckoutRequest(BaseModel):
    branch: str
    token: str
    cwd: str = "."


@router.get("/status")
def git_status(token: str = None, cwd: str = "."):
    verify_token(token)
    return run_git(["status"], cwd)


@router.get("/diff")
def git_diff(token: str = None, cwd: str = "."):
    verify_token(token)
    return run_git(["diff"], cwd)


@router.get("/log")
def git_log(token: str = None, cwd: str = ".", count: int = 20):
    verify_token(token)
    return run_git(["log", f"--oneline", f"-{count}"], cwd)


@router.get("/branch")
def git_branch(token: str = None, cwd: str = "."):
    verify_token(token)
    return run_git(["branch", "-a"], cwd)


@router.post("/add")
def git_add(token: str = None, cwd: str = ".", files: str = "."):
    verify_token(token)
    return run_git(["add", files], cwd)


@router.post("/commit")
def git_commit(req: CommitRequest):
    verify_token(req.token)
    return run_git(["commit", "-m", req.message], req.cwd)


@router.post("/push")
def git_push(req: PushRequest):
    verify_token(req.token)
    return run_git(["push", req.remote, req.branch], req.cwd)


@router.post("/pull")
def git_pull(token: str = None, cwd: str = "."):
    verify_token(token)
    return run_git(["pull"], cwd)


@router.post("/checkout")
def git_checkout(req: CheckoutRequest):
    verify_token(req.token)
    return run_git(["checkout", req.branch], req.cwd)


@router.post("/create-branch")
def git_create_branch(branch: str, token: str = None, cwd: str = "."):
    verify_token(token)
    return run_git(["checkout", "-b", branch], cwd)
