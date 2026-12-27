"""Check JSONL files before you train on them.

  python validate_dataset.py data/all.jsonl
  python validate_dataset.py data/train.jsonl data/validation.jsonl data/test.jsonl

Checks, for every line:
  1. valid JSON, with an id and messages (a user turn, then an assistant turn)
  2. neither turn is empty, and the answer is one short line (up to 25 words)
  3. no id and no question or answer appears twice
  4. across files: no question or answer is in two files (a test example must not be in train)

Exit code 0 means no errors, 1 means errors. Standard library only.
"""
import json
import re
import sys
from pathlib import Path

MAX_WORDS = 25


def norm(text):
    """Lowercase and drop punctuation, so a small edit does not hide a duplicate."""
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", text.lower())).strip()


errors, seen, counts = 0, {}, {}


def error(where, msg):
    global errors
    errors += 1
    print(f"ERROR   {where}: {msg}")


for name in sys.argv[1:] or sys.exit(__doc__):
    path, counts[Path(name).name] = Path(name), 0
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        where = f"{path.name}:{number}"
        try:
            row = json.loads(line)
            question, answer = (m["content"] for m in row["messages"])
            roles = [m["role"] for m in row["messages"]]
        except (ValueError, KeyError, TypeError):
            error(where, "not valid JSON, or no id/messages with a user and an assistant turn")
            continue
        counts[path.name] += 1
        where += f" ({row.get('id')})"
        if roles != ["user", "assistant"]:
            error(where, "messages must be user, then assistant")
        if not question.strip() or not answer.strip():
            error(where, "empty question or answer")
        if "\n" in answer.strip() or len(answer.split()) > MAX_WORDS:
            error(where, f"the answer must be one line of up to {MAX_WORDS} words")
        for kind, text in (("id", str(row.get("id"))), ("question", norm(question)), ("answer", norm(answer))):
            if (kind, text) in seen:
                other_file, other_where = seen[(kind, text)]
                what = "leakage: same" if other_file != path.name else "duplicate:"
                error(where, f"{what} {kind} as {other_where}")
            else:
                seen[(kind, text)] = (path.name, where)

print("files:  ", ", ".join(f"{k}: {v} examples" for k, v in counts.items()))
print(f"result:  {errors} errors")
sys.exit(1 if errors else 0)
