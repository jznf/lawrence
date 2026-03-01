#!/usr/bin/env python3
"""Simple task alignment check.

- Reads docs/tasks.md and looks for "In progress" items.
- If none found or git working tree is dirty for too long, prints warnings.
- Meant to be run via OpenClaw heartbeat once per minute.
"""
import subprocess
import sys
from pathlib import Path

TASK_FILE = Path("docs/tasks.md")


def read_tasks() -> str:
    return TASK_FILE.read_text()


def has_in_progress(text: str) -> bool:
    section = False
    for line in text.splitlines():
        line = line.strip()
        if line.lower().startswith("## in progress"):
            section = True
            continue
        if section and line.startswith("## "):
            break
        if section and line.startswith("- "):
            return True
    return False


def git_dirty() -> bool:
    result = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True)
    return bool(result.stdout.strip())


def main():
    text = read_tasks()
    warnings = []
    if not has_in_progress(text):
        warnings.append("No tasks marked as in progress.")
    if not has_in_progress(text) and not git_dirty():
        warnings.append("Working tree clean and no active task — risk of idling.")
    if git_dirty():
        warnings.append("Working tree has uncommitted changes.")

    if warnings:
        for w in warnings:
            print(f"[LAWRENCE TASK CHECK] {w}")
        sys.exit(1)
    else:
        print("[LAWRENCE TASK CHECK] alignment OK")


if __name__ == "__main__":
    main()
