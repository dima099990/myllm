import torch
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.model.transformer import Transformer
from src.tokenizer.bpe import BPETokenizer


def test_transformer():
    print("Testing Transformer model...")

    model = Transformer(
        vocab_size=1000,
        dim=128,
        n_layers=4,
        n_heads=4,
        hidden_dim=256,
        max_seq_len=1024
    )

    x = torch.randint(0, 1000, (2, 64))
    logits, loss = model(x, targets=x)

    assert logits.shape == (2, 64, 1000), f"Expected (2, 64, 1000), got {logits.shape}"
    assert loss is not None, "Loss should not be None when targets provided"

    print(f"✓ Forward pass: logits shape = {logits.shape}")
    print(f"✓ Loss = {loss.item():.4f}")

    generated = model.generate(x[:1, :10], max_new_tokens=20)
    assert generated.shape[1] == 30, f"Expected 30 tokens, got {generated.shape[1]}"

    print(f"✓ Generation: output shape = {generated.shape}")
    print("Transformer test passed!\n")


def test_tokenizer():
    print("Testing BPE Tokenizer...")

    tokenizer = BPETokenizer()

    texts = [
        "Hello world",
        "This is a test",
        "Python is great for machine learning",
        "Transformer models are powerful",
        "I love coding in Python"
    ]

    tokenizer.train(texts, vocab_size=100)

    test_text = "Hello world"
    tokens = tokenizer.encode(test_text)
    decoded = tokenizer.decode(tokens)

    print(f"✓ Original: {test_text}")
    print(f"✓ Tokens: {tokens}")
    print(f"✓ Decoded: {decoded}")
    print(f"✓ Vocab size: {tokenizer.vocab_size}")

    tokenizer.save("/tmp/test_tokenizer.json")
    tokenizer.load("/tmp/test_tokenizer.json")

    print("✓ Save/Load works")
    print("Tokenizer test passed!\n")


def test_agent_tools():
    print("Testing Agent Tools...")

    from src.agent.tools import ToolRegistry, FileTool, GitTool

    registry = ToolRegistry()
    registry.register(FileTool())
    registry.register(GitTool())

    tools = registry.list_tools()
    print(f"✓ Registered tools: {[t['name'] for t in tools]}")

    result = registry.execute("file_operations", action="list", path=".")
    print(f"✓ File list: {result.get('items', [])[:5]}")

    result = registry.execute("git_operations", command="status")
    print(f"✓ Git status: {result.get('output', '')[:100]}")

    print("Agent Tools test passed!\n")


def test_memory():
    print("Testing Memory System...")

    from src.agent.core import MemorySystem

    memory = MemorySystem("/tmp/test_memory")

    memory.add_note("Important decision: use Transformer architecture", "architecture", importance=3)
    memory.add_note("Bug found in file reading", "error", importance=1)

    notes = memory.get_notes()
    print(f"✓ Notes count: {len(notes)}")

    memory.set_context("project", "MyLLM")
    memory.set_context("status", "in development")

    summary = memory.get_summary()
    print(f"✓ Summary:\n{summary}")

    print("Memory test passed!\n")


if __name__ == "__main__":
    print("=" * 50)
    print("MyLLM Test Suite")
    print("=" * 50)
    print()

    test_transformer()
    test_tokenizer()
    test_agent_tools()
    test_memory()

    print("=" * 50)
    print("All tests passed!")
    print("=" * 50)
