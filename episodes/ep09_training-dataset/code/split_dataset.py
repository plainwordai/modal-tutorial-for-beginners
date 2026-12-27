"""Split data/all.jsonl into train, validation and test files.

  python split_dataset.py

Rows with a "split" field ("train", "validation" or "test") are placed exactly there. In our data the 5 test
questions are chosen by hand this way. The other rows are chosen at random with a fixed seed: 5 go to validation
(and, if fewer than 5 rows are marked as test, some go to test), the rest to train.
The choice is saved in data/split_assignment.json. When you add examples later and run this again,
the old examples KEEP their split and only the new ones are assigned. That keeps the test set untouched.

Examples with the same "group" value (an optional field) always land in the same split, so two almost
identical jokes cannot end up one in train and one in test.

Uses only the Python standard library.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

DATA = Path(__file__).parent / "data"
SEED = 7
N_TEST, N_VALIDATION = 5, 5
SPLITS = ("train", "validation", "test")


def read_rows(path):
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as e:
                sys.exit(f"{path.name}, line {number}: not valid JSON ({e})")
    return rows


def group_of(row):
    return row.get("group", row["id"])


def first_split(rows):
    fixed = {r["id"]: r["split"] for r in rows if r.get("split")}
    bad = {v for v in fixed.values() if v not in SPLITS}
    if bad:
        sys.exit(f"unknown split value(s) in all.jsonl: {sorted(bad)}")
    n_test = max(0, N_TEST - sum(1 for v in fixed.values() if v == "test"))
    rows = [r for r in rows if r["id"] not in fixed]
    groups = sorted({group_of(r) for r in rows})
    random.Random(SEED).shuffle(groups)
    sizes = {g: sum(1 for r in rows if group_of(r) == g) for g in groups}
    chosen = {"test": [], "validation": []}
    for name, wanted in (("test", n_test), ("validation", N_VALIDATION)):
        count = 0
        while groups and count < wanted:
            g = groups.pop(0)
            if count + sizes[g] > wanted:   # a group that does not fit goes back to the end
                groups.append(g)
                continue
            chosen[name].append(g)
            count += sizes[g]
    where = {g: name for name, gs in chosen.items() for g in gs}
    assignment = {r["id"]: where.get(group_of(r), "train") for r in rows}
    assignment.update(fixed)
    return assignment


def later_split(key):
    """New example after the first run: about 10% validation, 10% test, 80% train, by a hash."""
    bucket = int(hashlib.sha256(f"{SEED}:{key}".encode()).hexdigest(), 16) % 10
    return "validation" if bucket == 0 else "test" if bucket == 1 else "train"


def main():
    rows = read_rows(DATA / "all.jsonl")
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        sys.exit("duplicate ids in all.jsonl: fix them first (python validate_dataset.py data/all.jsonl)")

    memory = DATA / "split_assignment.json"
    if memory.exists():
        assignment = json.loads(memory.read_text())
        by_group = {}
        for r in rows:
            if r["id"] in assignment:
                by_group.setdefault(group_of(r), assignment[r["id"]])
        new = [r for r in rows if r["id"] not in assignment]
        for r in new:
            assignment[r["id"]] = r.get("split") or by_group.get(group_of(r)) or later_split(group_of(r))
        print(f"kept the split of {len(rows) - len(new)} existing examples, assigned {len(new)} new ones")
    else:
        assignment = first_split(rows)
        print("first run: created a new split")
    memory.write_text(json.dumps(assignment, indent=1, sort_keys=True) + "\n")

    files = {name: [] for name in SPLITS}
    for row in rows:
        files[assignment[row["id"]]].append(row)
    for name, items in files.items():
        with open(DATA / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for row in items:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
    for name in SPLITS:
        print(f"{name:<12}{len(files[name]):>4}  ids: {', '.join(r['id'] for r in files[name])}")


if __name__ == "__main__":
    main()
