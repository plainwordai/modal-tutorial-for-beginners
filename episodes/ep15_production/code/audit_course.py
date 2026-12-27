"""Episode 15, part 1: audit the course code against a short production checklist.

Runs on your laptop. No Modal, no cloud, no cost. It reads every .py file under ../../ (all episodes)
and reports, for each Modal function, class or server:

  - timeout        not set on a GPU or scheduled function: Modal uses its default (300 seconds)
  - max_containers not set on a GPU function: no limit on how many GPUs can start at once
  - proxy auth     a web endpoint without requires_proxy_auth=True
  - secrets        something that looks like a key written in the code

  python audit_course.py
"""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # the episodes/ folder
KEY_LOOKING = re.compile(r"\b(hf_[A-Za-z0-9]{20,}|wk-[A-Za-z0-9]{8,}|ws-[A-Za-z0-9]{8,}|sk-[A-Za-z0-9]{20,})\b")
DECORATORS = {"function", "cls", "server"}


def decorator_info(dec):
    """Return (kind, keyword names) for @app.function(...), @app.cls(...), @app.server(...) or None."""
    call = dec if isinstance(dec, ast.Call) else None
    target = call.func if call else dec
    if isinstance(target, ast.Attribute) and target.attr in DECORATORS:
        return target.attr, {k.arg for k in call.keywords} if call else set()
    if isinstance(target, ast.Attribute) and target.attr == "fastapi_endpoint":
        return "endpoint", {k.arg for k in call.keywords} if call else set()
    return None


def audit(path: Path):
    text = path.read_text()
    found = []
    for m in KEY_LOOKING.finditer(text):
        found.append((path, 0, "secret", "something that looks like a key: " + m.group(0)[:6] + "..."))
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return found
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for dec in node.decorator_list:
            info = decorator_info(dec)
            if not info:
                continue
            kind, kw = info
            if kind == "endpoint":
                if "requires_proxy_auth" not in kw:
                    found.append((path, node.lineno, "proxy auth", f"{node.name}: no requires_proxy_auth"))
                continue
            if kind != "server" and "timeout" not in kw and ("gpu" in kw or "schedule" in kw):
                found.append((path, node.lineno, "timeout", f"{node.name}: GPU or scheduled, not set (default 300 s)"))
            if "gpu" in kw and "max_containers" not in kw:
                found.append((path, node.lineno, "max_containers", f"{node.name}: GPU function, no limit"))
    return found


def main():
    files = sorted(p for p in ROOT.rglob("*.py") if "__pycache__" not in p.parts and p.name != Path(__file__).name)
    results = []
    for p in files:
        results += audit(p)
    for path, line, check, msg in results:
        print(f"{path.relative_to(ROOT)}:{line}  [{check}]  {msg}")
    counts = {}
    for _, _, check, _ in results:
        counts[check] = counts.get(check, 0) + 1
    print(f"\n{len(files)} files checked")
    for check in ("timeout", "max_containers", "proxy auth", "secret"):
        print(f"{check:16} {counts.get(check, 0)} finding(s)")
    return 1 if counts.get("secret") else 0


if __name__ == "__main__":
    sys.exit(main())
