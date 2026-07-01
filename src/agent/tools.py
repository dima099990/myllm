import os
import subprocess
import json
from typing import Dict, Any, Optional, List
from pathlib import Path


class Tool:
    def __init__(self, name: str, description: str, parameters: Dict[str, Any]):
        self.name = name
        self.description = description
        self.parameters = parameters

    def to_schema(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters
        }


class FileTool(Tool):
    def __init__(self):
        super().__init__(
            name="file_operations",
            description="Read, write, edit, and list files in the filesystem",
            parameters={
                "type": "object",
                "properties": {
                    "action": {"type": "string", "enum": ["read", "write", "edit", "list", "search"]},
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                    "old_text": {"type": "string"},
                    "new_text": {"type": "string"}
                },
                "required": ["action", "path"]
            }
        )

    def execute(self, **kwargs) -> Dict[str, Any]:
        action = kwargs.get("action")
        path = kwargs.get("path")

        try:
            if action == "read":
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                return {"success": True, "content": content}

            elif action == "write":
                content = kwargs.get("content", "")
                os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
                with open(path, "w", encoding="utf-8") as f:
                    f.write(content)
                return {"success": True, "message": f"File written: {path}"}

            elif action == "edit":
                old_text = kwargs.get("old_text")
                new_text = kwargs.get("new_text")
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                if old_text in content:
                    content = content.replace(old_text, new_text, 1)
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(content)
                    return {"success": True, "message": f"File edited: {path}"}
                else:
                    return {"success": False, "error": "Text not found in file"}

            elif action == "list":
                if os.path.isdir(path):
                    items = os.listdir(path)
                    return {"success": True, "items": items}
                else:
                    return {"success": False, "error": "Not a directory"}

            elif action == "search":
                results = []
                for root, dirs, files in os.walk(path):
                    for file in files:
                        file_path = os.path.join(root, file)
                        try:
                            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                                content = f.read()
                            if kwargs.get("pattern", "") in content:
                                results.append(file_path)
                        except:
                            pass
                return {"success": True, "results": results}

        except Exception as e:
            return {"success": False, "error": str(e)}


class GitTool(Tool):
    def __init__(self):
        super().__init__(
            name="git_operations",
            description="Execute git commands: status, diff, commit, push, pull, branch, checkout",
            parameters={
                "type": "object",
                "properties": {
                    "command": {"type": "string", "enum": ["status", "diff", "add", "commit", "push", "pull", "branch", "checkout", "log"]},
                    "args": {"type": "string"},
                    "message": {"type": "string"}
                },
                "required": ["command"]
            }
        )

    def execute(self, **kwargs) -> Dict[str, Any]:
        command = kwargs.get("command")
        args = kwargs.get("args", "")
        message = kwargs.get("message", "")

        try:
            if command == "status":
                result = subprocess.run(["git", "status"], capture_output=True, text=True)
                return {"success": result.returncode == 0, "output": result.stdout + result.stderr}

            elif command == "diff":
                result = subprocess.run(["git", "diff"] + args.split(), capture_output=True, text=True)
                return {"success": result.returncode == 0, "output": result.stdout}

            elif command == "add":
                result = subprocess.run(["git", "add"] + args.split(), capture_output=True, text=True)
                return {"success": result.returncode == 0, "output": result.stdout + result.stderr}

            elif command == "commit":
                result = subprocess.run(["git", "commit", "-m", message], capture_output=True, text=True)
                return {"success": result.returncode == 0, "output": result.stdout + result.stderr}

            elif command == "push":
                result = subprocess.run(["git", "push"] + args.split(), capture_output=True, text=True)
                return {"success": result.returncode == 0, "output": result.stdout + result.stderr}

            elif command == "pull":
                result = subprocess.run(["git", "pull"] + args.split(), capture_output=True, text=True)
                return {"success": result.returncode == 0, "output": result.stdout + result.stderr}

            elif command == "branch":
                result = subprocess.run(["git", "branch"] + args.split(), capture_output=True, text=True)
                return {"success": result.returncode == 0, "output": result.stdout + result.stderr}

            elif command == "checkout":
                result = subprocess.run(["git", "checkout"] + args.split(), capture_output=True, text=True)
                return {"success": result.returncode == 0, "output": result.stdout + result.stderr}

            elif command == "log":
                result = subprocess.run(["git", "log", "--oneline", "-20"], capture_output=True, text=True)
                return {"success": result.returncode == 0, "output": result.stdout}

        except Exception as e:
            return {"success": False, "error": str(e)}


class WebSearchTool(Tool):
    def __init__(self):
        super().__init__(
            name="web_search",
            description="Search the web for information using DuckDuckGo",
            parameters={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "num_results": {"type": "integer"}
                },
                "required": ["query"]
            }
        )

    def execute(self, **kwargs) -> Dict[str, Any]:
        try:
            from duckduckgo_search import DDGS
            query = kwargs.get("query", "")
            num_results = kwargs.get("num_results", 5)

            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=num_results))

            return {"success": True, "results": results}
        except ImportError:
            return {"success": False, "error": "duckduckgo_search not installed. Run: pip install duckduckgo-search"}
        except Exception as e:
            return {"success": False, "error": str(e)}


class ShellTool(Tool):
    def __init__(self):
        super().__init__(
            name="shell",
            description="Execute shell commands (use with caution)",
            parameters={
                "type": "object",
                "properties": {
                    "command": {"type": "string"},
                    "cwd": {"type": "string"}
                },
                "required": ["command"]
            }
        )

    def execute(self, **kwargs) -> Dict[str, Any]:
        command = kwargs.get("command")
        cwd = kwargs.get("cwd", os.getcwd())

        try:
            result = subprocess.run(
                command,
                shell=True,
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
            return {"success": False, "error": "Command timed out after 30 seconds"}
        except Exception as e:
            return {"success": False, "error": str(e)}


class ToolRegistry:
    def __init__(self):
        self.tools: Dict[str, Tool] = {}

    def register(self, tool: Tool):
        self.tools[tool.name] = tool

    def get(self, name: str) -> Optional[Tool]:
        return self.tools.get(name)

    def list_tools(self) -> List[Dict[str, Any]]:
        return [tool.to_schema() for tool in self.tools.values()]

    def execute(self, name: str, **kwargs) -> Dict[str, Any]:
        tool = self.get(name)
        if not tool:
            return {"success": False, "error": f"Tool '{name}' not found"}
        return tool.execute(**kwargs)
