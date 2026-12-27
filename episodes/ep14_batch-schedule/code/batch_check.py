"""Episode 14, part 1: run one function over many inputs, in parallel.

We reuse the 24 answers from the Episode 12 evaluation (data/answers.jsonl) and check the
shape of each answer on Modal: one line, 20 words or fewer, finished. Each answer is one
input of .map(), so Modal can check many of them at the same time.

  modal run batch_check.py
  modal run batch_check.py --bad-row     (adds one broken row, to see how errors are handled)

This runs on a CPU, no GPU.
"""
import json
from pathlib import Path

import modal

MAX_WORDS = 20  # "short" means this many words or fewer (the same rule as Episode 12)

app = modal.App("ep14-batch")


def shape_of(row: dict) -> dict:
    """The same three checks as Episode 12 (plain Python, no Modal)."""
    answer = row["answer"]
    words = len(answer.split())
    one_line = "\n" not in answer
    short = words <= MAX_WORDS
    finished = bool(row["finished"])
    return {
        "version": row["version"],
        "words": words,
        "good_shape": one_line and short and finished,
    }


@app.function()
def check_shape(row: dict) -> dict:
    return shape_of(row)


def summarize(results: list) -> dict:
    """Per version: how many answers had a good shape, out of how many. Errors are counted apart."""
    out = {}
    for r in results:
        if isinstance(r, Exception):
            out["errors"] = out.get("errors", 0) + 1
            continue
        v = out.setdefault(r["version"], {"good_shape": 0, "answers": 0})
        v["answers"] += 1
        v["good_shape"] += int(r["good_shape"])
    return out


@app.local_entrypoint()
def main(bad_row: bool = False):
    rows = [json.loads(line) for line in (Path(__file__).parent / "data" / "answers.jsonl").read_text().splitlines()]
    if bad_row:
        rows.append({"version": "base", "finished": True})  # no "answer": check_shape will raise KeyError
    print(f"{len(rows)} answers")
    # .map() runs check_shape on every row in parallel. The results come back in the same order.
    # return_exceptions=True: one bad row gives an exception in the list instead of stopping the run.
    results = list(check_shape.map(rows, return_exceptions=True))
    for version, s in summarize(results).items():
        if version == "errors":
            print(f"errors: {s}")
        else:
            print(f"{version:24} good shape {s['good_shape']}/{s['answers']}")
