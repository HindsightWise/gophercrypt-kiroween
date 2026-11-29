"""Negative-control mutation tripwire for devpost-kiroween-31667."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _run_mutated(rel_path: str, old_token: str, new_token: str) -> int:
    with tempfile.TemporaryDirectory(prefix="kiroween_negctl_") as tmp:
        work = Path(tmp)
        for item in ("src", "tests", ".kiro", "LICENSE", ".gitignore", "web"):
            src = PROJECT_ROOT / item
            dst = work / item
            if src.is_dir():
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)
        target = work / rel_path
        content = target.read_text(encoding="utf-8")
        if old_token not in content:
            print(f"MUTATION_SETUP_ERROR: {old_token!r} not found", file=sys.stderr)
            return 0
        target.write_text(content.replace(old_token, new_token, 1), encoding="utf-8")
        proc = subprocess.run(
            ["python3", "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"],
            cwd=str(work),
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            print(f"EXPECTED_REJECTION: test suite caught mutation in {rel_path}", file=sys.stderr)
            return 1
        return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--corrupt-path-traversal", action="store_true")
    group.add_argument("--corrupt-crlf-guard", action="store_true")
    args = parser.parse_args(argv)

    if args.corrupt_path_traversal:
        return _run_mutated(
            "src/features/gopher_server/__init__.py",
            'if any(seg == ".." for seg in parts):',
            "if False:",
        )
    if args.corrupt_crlf_guard:
        return _run_mutated(
            "src/kernel/rfc1436.py",
            "if any(ch in value for ch in _FORBIDDEN_WIRE_CHARS):",
            "if False:",
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
