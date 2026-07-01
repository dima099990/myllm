#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path

def run_tests():
    print("=" * 50)
    print("Running MyLLM Test Suite")
    print("=" * 50)
    print()

    test_file = Path(__file__).parent / "tests" / "test_core.py"

    result = subprocess.run(
        [sys.executable, str(test_file)],
        capture_output=True,
        text=True
    )

    print(result.stdout)
    if result.stderr:
        print("STDERR:")
        print(result.stderr)

    return result.returncode == 0

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
