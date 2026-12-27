"""Fail if private material is present in this public repository.

Run before every push:  python tools/check_public.py
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = {".git", ".venv", "venv", "node_modules"}
BAD_SUFFIX = {".pdf", ".pptx", ".ipynb_private"}
BAD_NAME = ("book-chapter", "episode-plan", "instruction.md", ".env")
BAD_DIRS = {"book", "slides", "_archive"}

problems = []
for p in ROOT.rglob("*"):
    if any(part in SKIP for part in p.relative_to(ROOT).parts):
        continue
    rel = p.relative_to(ROOT)
    if p.is_dir() and p.name in BAD_DIRS:
        problems.append(f"private folder: {rel}")
    elif p.is_file():
        if p.suffix.lower() in BAD_SUFFIX or any(b in p.name for b in BAD_NAME):
            problems.append(f"private file: {rel}")

if problems:
    print("NOT SAFE TO PUBLISH:")
    print("\n".join("  " + x for x in problems))
    sys.exit(1)
print("OK: no private material found.")
