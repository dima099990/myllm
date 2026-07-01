import torch
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.model.transformer import Transformer
from src.tokenizer.bpe import BPETokenizer
from src.training.trainer import Trainer
from src.inference.engine import InferenceEngine
from src.agent.tools import ToolRegistry, FileTool, GitTool, WebSearchTool, ShellTool
from src.agent.core import Agent, MemorySystem
from src.utils.cli import CLIInterface


class MyLLM:
    def __init__(self, model_path: str = None, device: str = None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.cli = CLIInterface()

        self.tokenizer = BPETokenizer()
        if model_path and os.path.exists(model_path + ".tokenizer.json"):
            self.tokenizer.load(model_path + ".tokenizer.json")

        self.model = Transformer(
            vocab_size=self.tokenizer.vocab_size or 32000,
            dim=2048,
            n_layers=16,
            n_heads=16,
            hidden_dim=5632,
            max_seq_len=1000000
        )

        if model_path and os.path.exists(model_path + ".pt"):
            checkpoint = torch.load(model_path + ".pt", map_location=self.device)
            self.model.load_state_dict(checkpoint['model_state_dict'])

        self.model = self.model.to(self.device)
        self.model.eval()

        self.inference_engine = InferenceEngine(self.model, self.tokenizer, self.device)

        self.tool_registry = ToolRegistry()
        self.tool_registry.register(FileTool())
        self.tool_registry.register(GitTool())
        self.tool_registry.register(WebSearchTool())
        self.tool_registry.register(ShellTool())

        self.memory = MemorySystem()
        self.agent = Agent(self.inference_engine, self.tool_registry, self.memory)

    def train(
        self,
        data_path: str,
        vocab_size: int = 32000,
        epochs: int = 1,
        batch_size: int = 4,
        learning_rate: float = 3e-4,
        max_seq_len: int = 2048,
        save_dir: str = "checkpoints"
    ):
        self.cli.print_step("Loading training data...", "running")

        with open(data_path, "r", encoding="utf-8") as f:
            texts = f.readlines()

        self.cli.print_step("Training tokenizer...", "running")
        self.tokenizer.train(texts, vocab_size)
        self.tokenizer.save(os.path.join(save_dir, "model.tokenizer.json"))

        self.model = Transformer(
            vocab_size=self.tokenizer.vocab_size,
            dim=2048,
            n_layers=16,
            n_heads=16,
            hidden_dim=5632,
            max_seq_len=max_seq_len
        ).to(self.device)

        optimizer = torch.optim.AdamW(self.model.parameters(), lr=learning_rate)
        scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)

        trainer = Trainer(
            model=self.model,
            optimizer=optimizer,
            scheduler=scheduler,
            device=self.device,
            checkpoint_dir=save_dir
        )

        from torch.utils.data import DataLoader
        from src.training.trainer import TextDataset

        dataset = TextDataset(texts, self.tokenizer, max_seq_len)
        train_loader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

        self.cli.print_step("Starting training...", "running")
        trainer.train(train_loader, num_epochs=epochs)

        self.cli.print_step("Training complete!", "completed")

    def chat(self):
        self.cli.print_welcome()

        while True:
            try:
                user_input = self.cli.prompt_user()

                if user_input.lower() == "/exit":
                    self.cli.console.print("[yellow]Goodbye![/yellow]")
                    break

                elif user_input.lower() == "/clear":
                    self.agent.context_window = self.agent.context_window.__class__()
                    self.cli.console.print("[green]Conversation cleared.[/green]")
                    continue

                elif user_input.lower() == "/help":
                    self._show_help()
                    continue

                elif user_input.lower() == "/files":
                    self.cli.print_file_tree()
                    continue

                elif user_input.lower() == "/git":
                    self._handle_git()
                    continue

                elif user_input.lower() == "/memory":
                    notes = self.memory.get_notes()
                    context = self.memory.context
                    self.cli.print_memory(notes, context)
                    continue

                self.cli.print_step("Thinking...", "running")

                for chunk in self.agent.process_message_stream(user_input):
                    self.cli.print_response(chunk, streaming=True)

                suggestions = self._generate_suggestions(user_input)
                if suggestions:
                    self.cli.print_suggestions(suggestions)

            except KeyboardInterrupt:
                self.cli.console.print("\n[yellow]Interrupted. Type /exit to quit.[/yellow]")
            except Exception as e:
                self.cli.print_error(str(e))

    def _show_help(self):
        help_text = """
## Available Commands

- `/help` - Show this help message
- `/clear` - Clear conversation history
- `/files` - Browse project files
- `/git` - Git operations
- `/memory` - View saved notes and context
- `/exit` - Exit the assistant

## Natural Language

Simply type your request in natural language:
- "Read the file main.py"
- "Create a new Python script for data processing"
- "Fix the bug in utils.py"
- "Commit my changes with message 'fix: resolve import error'"
- "Search the web for Python async best practices"
"""
        self.cli.console.print(Panel(Markdown(help_text), title="Help", border_style="blue"))

    def _handle_git(self):
        self.cli.console.print("[bold]Git Operations:[/bold]")
        self.cli.console.print("1. Status")
        self.cli.console.print("2. Diff")
        self.cli.console.print("3. Add all")
        self.cli.console.print("4. Commit")
        self.cli.console.print("5. Push")
        self.cli.console.print("6. Pull")
        self.cli.console.print("7. Log")

        choice = self.cli.prompt_user("Select operation (1-7)")

        result = self.tool_registry.execute("git_operations", command="status")
        if choice == "1":
            self.cli.print_git_status(result.get("output", ""))
        elif choice == "4":
            message = self.cli.prompt_user("Commit message")
            result = self.tool_registry.execute("git_operations", command="commit", message=message)
            self.cli.print_git_status(result.get("output", ""))

    def _generate_suggestions(self, user_input: str) -> list:
        suggestions = []

        if "file" in user_input.lower():
            suggestions.append("Read the file contents")
            suggestions.append("Edit the file")
            suggestions.append("Create a backup")

        if "error" in user_input.lower() or "bug" in user_input.lower():
            suggestions.append("Run tests to verify")
            suggestions.append("Check git diff")
            suggestions.append("Search for similar issues")

        if "git" in user_input.lower():
            suggestions.append("View git status")
            suggestions.append("Create a new branch")
            suggestions.append("Push changes")

        return suggestions[:3]


def main():
    import argparse

    parser = argparse.ArgumentParser(description="MyLLM - Personal AI Assistant")
    parser.add_argument("--model", type=str, help="Path to trained model")
    parser.add_argument("--train", type=str, help="Path to training data")
    parser.add_argument("--device", type=str, default=None, help="Device (cuda/cpu)")
    parser.add_argument("--epochs", type=int, default=1, help="Training epochs")
    parser.add_argument("--batch-size", type=int, default=4, help="Batch size")

    args = parser.parse_args()

    myllm = MyLLM(model_path=args.model, device=args.device)

    if args.train:
        myllm.train(
            data_path=args.train,
            epochs=args.epochs,
            batch_size=args.batch_size
        )
    else:
        myllm.chat()


if __name__ == "__main__":
    main()
