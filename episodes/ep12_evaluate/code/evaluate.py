"""Episode 12: compare four versions of the model on the same questions.

                         no instruction        with the instruction
  without the adapter    base                  base+instruction
  with the adapter       fine-tuned            fine-tuned+instruction

The instruction is "Answer with one short funny line." The adapter is the one from Episode 11.
Comparison 1, no instruction: base against fine-tuned shows what training changed.
Comparison 2, with the instruction: base+instruction against fine-tuned+instruction shows
whether training still adds anything. (The adapter was trained WITHOUT an instruction, so
fine-tuned+instruction is a prompt it never saw in training.) To ask "was training needed?",
compare base+instruction with fine-tuned.

Run (needs the Volumes from Episode 11: ep11-weights and ep11-outputs):
  modal run evaluate.py

It asks the 5 test questions from Episode 9, the classic question, and any
questions you add to data/extra_questions.txt. It prints a table, and saves
results/results.json, results/results.csv and results/results.md next to this file.

What a script can measure: is the answer ONE line, SHORT, and did it FINISH
(not cut off)? What a script cannot measure: is it funny. For that, read the answers.
"""
import csv
import json
import os
import time
from pathlib import Path

import modal

# ---- Same model and adapter as Episode 11 -----------------------------------
WEIGHTS_DIR = "/weights/qwen2.5-1.5b-instruct"
ADAPTER_DIR = "/outputs/chicken-lora"

# ---- The three versions -----------------------------------------------------
INSTRUCTION = "Answer with one short funny line."
# Two comparisons, no instruction first, then with the instruction.
VERSIONS = ["base", "fine-tuned", "base+instruction", "fine-tuned+instruction"]

# ---- What we measure --------------------------------------------------------
CLASSIC = "Why did the chicken cross the road?"  # not in the training data
MAX_NEW_TOKENS = 60  # same limit as Episode 11
MAX_WORDS = 20  # "short" means this many words or fewer

# The GPU can be changed without editing the file: EP12_GPU=A10G modal run ...
GPU = os.environ.get("EP12_GPU", "L4")

# ---- Modal setup ------------------------------------------------------------
# Pinned versions (the same ones as Episode 11, without the training libraries).
image = modal.Image.debian_slim(python_version="3.12").pip_install(
    "torch==2.15.0",
    "transformers==5.20.2",
    "peft==0.22.0",
    "accelerate==1.16.0",
)
app = modal.App("ep12-evaluate")
weights = modal.Volume.from_name("ep11-weights")  # created in Episode 11
outputs = modal.Volume.from_name("ep11-outputs")  # holds the adapter from Episode 11


def run_eval(model_dir: str, adapter_dir: str, questions: list, device: str = "cuda") -> list:
    """Answer every question with all four versions. Plain Python: Modal only decides where it runs."""
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    dtype = torch.bfloat16 if device == "cuda" else torch.float32
    tokenizer = AutoTokenizer.from_pretrained(model_dir)
    base = AutoModelForCausalLM.from_pretrained(model_dir, dtype=dtype).to(device)
    model = PeftModel.from_pretrained(base, adapter_dir).eval()
    eos_ids = {tokenizer.eos_token_id, tokenizer.convert_tokens_to_ids("<|im_end|>")}

    def answer(question: str, system: str | None) -> dict:
        messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": question}]
        text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = tokenizer(text, return_tensors="pt").to(device)
        start = time.time()
        with torch.no_grad():
            out = model.generate(**inputs, max_new_tokens=MAX_NEW_TOKENS, do_sample=False)
        if device == "cuda":
            torch.cuda.synchronize()
        seconds = time.time() - start
        new = out[0][inputs["input_ids"].shape[1]:]
        text_out = tokenizer.decode(new, skip_special_tokens=True).strip()
        words = len(text_out.split())
        one_line = "\n" not in text_out
        finished = any(int(t) in eos_ids for t in new)
        return {
            "answer": text_out,
            "words": words,
            "new_tokens": int(len(new)),
            "seconds": round(seconds, 2),
            "one_line": one_line,
            "short": words <= MAX_WORDS,
            "finished": finished,
            "good_shape": one_line and words <= MAX_WORDS and finished,
        }

    def run_version(version: str, question: str) -> dict:
        system = INSTRUCTION if version.endswith("+instruction") else None
        if version.startswith("fine-tuned"):
            return answer(question, system)  # adapter on
        with model.disable_adapter():  # the adapter is off: this is the base model
            return answer(question, system)

    run_version("base", CLASSIC)  # warm-up, so the first timing is not unfairly slow
    rows = []
    for q in questions:
        rows.append({"question": q, **{v: run_version(v, q) for v in VERSIONS}})
    return rows


def summarize(rows: list) -> dict:
    """The numbers a script can measure, per version."""
    out = {}
    for v in VERSIONS:
        cells = [r[v] for r in rows]
        n = len(cells)
        out[v] = {
            "questions": n,
            "good_shape": sum(c["good_shape"] for c in cells),
            "one_line": sum(c["one_line"] for c in cells),
            "short": sum(c["short"] for c in cells),
            "finished": sum(c["finished"] for c in cells),
            "mean_words": round(sum(c["words"] for c in cells) / n, 1),
            "mean_seconds": round(sum(c["seconds"] for c in cells) / n, 2),
        }
    return out


def to_markdown(rows: list, summary: dict, references: dict) -> str:
    lines = [f"# Results: base, instruction, fine-tuned", "",
             f"Decoding: greedy, at most {MAX_NEW_TOKENS} new tokens. 'short' = {MAX_WORDS} words or fewer. 'good shape' = one line, short, and finished (not cut off).", "",
             "| Version | Good shape | One line | Short | Finished | Mean words | Mean seconds |", "|---|---|---|---|---|---|---|"]
    for v in VERSIONS:
        s = summary[v]
        n = s["questions"]
        lines.append(f"| {v} | {s['good_shape']}/{n} | {s['one_line']}/{n} | {s['short']}/{n} | {s['finished']}/{n} | {s['mean_words']} | {s['mean_seconds']} |")
    lines += ["", "## Side by side", ""]
    for r in rows:
        lines.append(f"**Q: {r['question']}**")
        if r["question"] in references:
            lines.append(f"- reference: {references[r['question']]}")
        for v in VERSIONS:
            a = r[v]["answer"].replace("\n", " / ")
            lines.append(f"- {v}: {a}")
        lines.append("")
    return "\n".join(lines)


@app.function(image=image, gpu=GPU, volumes={"/weights": weights, "/outputs": outputs}, timeout=1800)
def evaluate(questions: list) -> list:
    return run_eval(WEIGHTS_DIR, ADAPTER_DIR, questions, device="cuda")


def load_questions(data_dir: Path) -> tuple:
    """The 5 test questions (with reference answers), the classic question, then your extra questions."""
    rows = [json.loads(line) for line in (data_dir / "test.jsonl").read_text().splitlines() if line.strip()]
    references = {r["messages"][0]["content"]: r["messages"][1]["content"] for r in rows}
    questions = list(references) + [CLASSIC]
    extra = data_dir / "extra_questions.txt"
    if extra.exists():
        for line in extra.read_text().splitlines():
            if line.strip() and not line.startswith("#"):
                questions.append(line.strip())
    return questions, references


def save_results(rows: list, summary: dict, references: dict, out_dir: Path) -> None:
    out_dir.mkdir(exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps({"summary": summary, "rows": rows}, indent=2))
    with open(out_dir / "results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["question", "version", "answer", "words", "new_tokens", "seconds", "one_line", "short", "finished", "good_shape"])
        for r in rows:
            for v in VERSIONS:
                c = r[v]
                w.writerow([r["question"], v, c["answer"].replace("\n", " / "), c["words"], c["new_tokens"], c["seconds"], c["one_line"], c["short"], c["finished"], c["good_shape"]])
    (out_dir / "results.md").write_text(to_markdown(rows, summary, references))


@app.local_entrypoint()
def main():
    here = Path(__file__).parent
    questions, references = load_questions(here / "data")
    print(f"{len(questions)} questions x {len(VERSIONS)} versions")
    rows = evaluate.remote(questions)
    summary = summarize(rows)
    save_results(rows, summary, references, here / "results")
    print(to_markdown(rows, summary, references))
    print("\nsaved results/results.json, results.csv and results.md")
