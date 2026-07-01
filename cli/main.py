#!/usr/bin/env python3
import sys
import os
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from cli.client import MyLLMClient


def load_config():
    config_dir = Path.home() / ".myllm"
    config_file = config_dir / "client.json"

    if config_file.exists():
        with open(config_file) as f:
            return json.load(f)
    return {}


def save_config(config: dict):
    config_dir = Path.home() / ".myllm"
    config_dir.mkdir(exist_ok=True)
    config_file = config_dir / "client.json"

    with open(config_file, "w") as f:
        json.dump(config, f, indent=2)


def get_client() -> MyLLMClient:
    config = load_config()
    if "server_url" not in config or "api_key" not in config:
        print("Not connected. Run: myllm connect <server_url>")
        sys.exit(1)
    return MyLLMClient(config["server_url"], config["api_key"])


def cmd_connect(args):
    if len(args) < 1:
        print("Usage: myllm connect <server_url>")
        return

    server_url = args[0]
    print(f"Connecting to {server_url}...")

    import requests
    try:
        resp = requests.get(f"{server_url}/api/health", timeout=5)
        if resp.status_code != 200:
            print("Server is not responding")
            return
    except Exception as e:
        print(f"Cannot reach server: {e}")
        return

    api_key = input("Enter API key: ").strip()
    if not api_key:
        print("API key required")
        return

    client = MyLLMClient(server_url, api_key)
    if client.validate():
        save_config({"server_url": server_url, "api_key": api_key})
        print(f"Connected to {server_url}")
    else:
        print("Invalid API key")


def cmd_disconnect(args):
    config_dir = Path.home() / ".myllm"
    config_file = config_dir / "client.json"
    if config_file.exists():
        config_file.unlink()
    print("Disconnected")


def cmd_chat(args):
    client = get_client()

    if args:
        message = " ".join(args)
        print(f"\nYou: {message}\n")
        print("Assistant: ", end="", flush=True)
        for chunk in client.chat_stream(message):
            print(chunk, end="", flush=True)
        print("\n")
    else:
        print("MyLLM Chat (type /exit to quit)\n")
        while True:
            try:
                user_input = input("You: ").strip()
                if not user_input:
                    continue
                if user_input == "/exit":
                    break

                print("Assistant: ", end="", flush=True)
                for chunk in client.chat_stream(user_input):
                    print(chunk, end="", flush=True)
                print("\n")
            except KeyboardInterrupt:
                print("\n")
                break


def cmd_files(args):
    client = get_client()

    if not args:
        path = "."
    else:
        path = args[0]

    tree = client.get_file_tree(path)
    print_tree(tree.get("tree", []), "")


def print_tree(items, prefix):
    if not items:
        return

    for i, item in enumerate(items):
        is_last = i == len(items) - 1
        connector = "└── " if is_last else "├── "
        name = item["name"]

        if item["type"] == "directory":
            print(f"{prefix}{connector}📁 {name}")
            print_tree(item.get("children", []), prefix + ("    " if is_last else "│   "))
        else:
            size = item.get("size", 0)
            print(f"{prefix}{connector}📄 {name} ({size} bytes)")


def cmd_read(args):
    client = get_client()

    if not args:
        print("Usage: myllm read <file_path>")
        return

    content = client.read_file(args[0])
    print(content)


def cmd_write(args):
    client = get_client()

    if len(args) < 2:
        print("Usage: myllm write <file_path> <content>")
        return

    path = args[0]
    content = " ".join(args[1:])

    if client.write_file(path, content):
        print(f"Written to {path}")
    else:
        print("Failed to write file")


def cmd_edit(args):
    client = get_client()

    if len(args) < 3:
        print("Usage: myllm edit <file_path> <old_text> <new_text>")
        return

    path = args[0]
    old_text = args[1]
    new_text = args[2]

    if client.edit_file(path, old_text, new_text):
        print(f"Edited {path}")
    else:
        print("Failed to edit file")


def cmd_git(args):
    client = get_client()

    if not args:
        result = client.git_status()
        print(result.get("stdout", "Not a git repository"))
        return

    subcmd = args[0]

    if subcmd == "status":
        result = client.git_status()
        print(result.get("stdout", ""))
    elif subcmd == "diff":
        diff = client.git_diff()
        print(diff)
    elif subcmd == "commit":
        if len(args) < 2:
            print("Usage: myllm git commit <message>")
            return
        result = client.git_commit(" ".join(args[1:]))
        print(result.get("stdout", result.get("error", "")))
    elif subcmd == "push":
        result = client.git_push()
        print(result.get("stdout", result.get("error", "")))
    elif subcmd == "pull":
        result = client.git_pull()
        print(result.get("stdout", result.get("error", "")))
    else:
        print(f"Unknown git command: {subcmd}")


def cmd_run(args):
    client = get_client()

    if not args:
        print("Usage: myllm run <command>")
        return

    command = " ".join(args)
    result = client.exec_command(command)

    if result.get("success"):
        print(result.get("stdout", ""))
    else:
        print(result.get("error", result.get("stderr", "Command failed")))


def cmd_search(args):
    client = get_client()

    if len(args) < 2:
        print("Usage: myllm search <path> <pattern>")
        return

    results = client.search_files(args[0], args[1])
    for r in results:
        print(r)


def cmd_status(args):
    client = get_client()
    if client.validate():
        print("Connected")
    else:
        print("Disconnected")


def main():
    commands = {
        "connect": cmd_connect,
        "disconnect": cmd_disconnect,
        "chat": cmd_chat,
        "files": cmd_files,
        "read": cmd_read,
        "write": cmd_write,
        "edit": cmd_edit,
        "git": cmd_git,
        "run": cmd_run,
        "search": cmd_search,
        "status": cmd_status,
    }

    if len(sys.argv) < 2 or sys.argv[1] in ["-h", "--help"]:
        print("MyLLM CLI - Remote AI Assistant")
        print()
        print("Usage: myllm <command> [args]")
        print()
        print("Commands:")
        print("  connect <url>      Connect to server")
        print("  disconnect         Disconnect from server")
        print("  chat [message]     Start chat or send message")
        print("  files [path]       Browse files")
        print("  read <file>        Read file content")
        print("  write <file> <content>  Write to file")
        print("  edit <file> <old> <new>  Edit file")
        print("  git <subcmd>       Git operations")
        print("  run <command>      Execute command")
        print("  search <path> <pattern>  Search files")
        print("  status             Check connection")
        return

    cmd = sys.argv[1]
    args = sys.argv[2:]

    if cmd in commands:
        commands[cmd](args)
    else:
        print(f"Unknown command: {cmd}")


if __name__ == "__main__":
    main()
