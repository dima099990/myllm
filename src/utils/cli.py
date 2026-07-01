from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.tree import Tree
from rich.syntax import Syntax
from rich.prompt import Prompt, Confirm
from rich.live import Live
from rich.table import Table
from rich.layout import Layout
from rich.text import Text
import os
import sys
from typing import Optional


class CLIInterface:
    def __init__(self):
        self.console = Console()
        self.current_dir = os.getcwd()

    def print_welcome(self):
        welcome_text = """
# MyLLM Assistant

Your personal AI coding assistant.

**Commands:**
- Type your request in natural language
- `/help` - Show available commands
- `/clear` - Clear conversation history
- `/exit` - Exit the assistant
- `/files` - Browse project files
- `/git` - Git operations
- `/memory` - View saved notes
"""
        self.console.print(Panel(Markdown(welcome_text), title="Welcome", border_style="blue"))

    def print_response(self, response: str, streaming: bool = True):
        if streaming:
            self._stream_response(response)
        else:
            self.console.print(Panel(Markdown(response), border_style="green"))

    def _stream_response(self, response: str):
        with Live(console=self.console, refresh_per_second=10) as live:
            displayed = ""
            for char in response:
                displayed += char
                if len(displayed) % 5 == 0:
                    live.update(Panel(Markdown(displayed + "▌"), border_style="green"))
            live.update(Panel(Markdown(displayed), border_style="green"))

    def print_step(self, step: str, status: str = "pending"):
        icons = {
            "pending": "⏳",
            "running": "🔄",
            "completed": "✅",
            "error": "❌"
        }
        icon = icons.get(status, "❓")
        self.console.print(f"  {icon} {step}")

    def print_tool_result(self, tool_name: str, result: dict, success: bool):
        if success:
            self.console.print(f"  ✅ [{tool_name}] Success")
            if "output" in result:
                self.console.print(f"     {result['output'][:200]}")
        else:
            self.console.print(f"  ❌ [{tool_name}] Error: {result.get('error', 'Unknown')}")

    def print_file_tree(self, path: str = ".", max_depth: int = 3):
        tree = Tree(f"📁 {path}")
        self._add_to_tree(tree, path, max_depth, 0)
        self.console.print(tree)

    def _add_to_tree(self, tree: Tree, path: str, max_depth: int, current_depth: int):
        if current_depth >= max_depth:
            return

        try:
            items = sorted(os.listdir(path))
            dirs = [i for i in items if os.path.isdir(os.path.join(path, i))]
            files = [i for i in items if os.path.isfile(os.path.join(path, i))]

            for d in dirs[:10]:
                if not d.startswith('.'):
                    branch = tree.add(f"📁 {d}")
                    self._add_to_tree(branch, os.path.join(path, d), max_depth, current_depth + 1)

            for f in files[:20]:
                if not f.startswith('.'):
                    tree.add(f"📄 {f}")
        except PermissionError:
            tree.add("⚠️ Permission denied")

    def print_git_status(self, status: str):
        self.console.print(Panel(status, title="Git Status", border_style="yellow"))

    def print_memory(self, notes: list, context: dict):
        table = Table(title="Memory")
        table.add_column("Category", style="cyan")
        table.add_column("Content", style="white")
        table.add_column("Importance", style="yellow")

        for note in notes:
            table.add_row(note.category, note.content[:100], str(note.importance))

        if context:
            self.console.print("\n[bold]Project Context:[/bold]")
            for key, value in context.items():
                self.console.print(f"  {key}: {value}")

        self.console.print(table)

    def prompt_user(self, message: str = "You") -> str:
        return Prompt.ask(f"[bold green]{message}[/bold green]")

    def confirm_action(self, message: str) -> bool:
        return Confirm.ask(f"[bold yellow]{message}[/bold yellow]")

    def print_error(self, error: str):
        self.console.print(Panel(f"[red]{error}[/red]", title="Error", border_style="red"))

    def print_suggestions(self, suggestions: list):
        self.console.print("\n[bold]Suggested next steps:[/bold]")
        for i, suggestion in enumerate(suggestions, 1):
            self.console.print(f"  {i}. {suggestion}")

    def clear_screen(self):
        os.system('clear' if os.name != 'nt' else 'cls')

    def print_code(self, code: str, language: str = "python"):
        syntax = Syntax(code, language, theme="monokai", line_numbers=True)
        self.console.print(syntax)
