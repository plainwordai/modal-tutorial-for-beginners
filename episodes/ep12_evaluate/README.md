# Episode 12: Evaluate Base vs. Fine-Tuned Model

Code for **Modal Tutorial #12: Evaluate Base vs. Fine-Tuned Model**.

Use the same virtual environment as before. Run from the `code/` folder. You need the two Volumes from Episode 11 (`ep11-weights` with the base model, `ep11-outputs` with the adapter). If you deleted them, run Episode 11 again first.

**This episode uses a GPU and is billed per second while the job runs.** It is one short job: it loads the model once and answers a few questions four ways. Check Modal's pricing page and your usage page. Cost = GPU seconds x the price per second of your GPU. Building the image is not GPU time.

## What it compares

The same questions, four versions, greedy decoding (the same answer every time):

| Version | What it is |
|---|---|
| `base` | The base model, just the question |
| `base+instruction` | The base model, plus the instruction "Answer with one short funny line." |
| `fine-tuned` | The base model with the Episode 11 adapter, just the question |
| `fine-tuned+instruction` | The adapter on, plus the same instruction |

Base against fine-tuned shows what training changed. Instruction against fine-tuned shows whether training was needed. The last version shows whether the two help each other. The adapter was trained **without** an instruction, so that prompt is one it never saw in training.

The questions: the 5 test questions from Episode 9 (`data/test.jsonl`, the model never trained on them), the classic "Why did the chicken cross the road?", and any you add to `data/extra_questions.txt`.

## Run it

| Step | Command |
|---|---|
| Evaluate (one GPU job, saves `results/`) | `modal run evaluate.py` |

It prints a table and the side-by-side answers, and saves `results/results.json`, `results.csv` and `results.md` in this folder.

## What a script can and cannot measure

A script can check three things: is the answer **one line**, is it **short** (20 words or fewer), did it **finish** (not cut off at the 60-token limit). "Good shape" means all three.

A script cannot tell if a joke is **funny**. Read the side-by-side answers for that. With 6 questions this is a first look, not a statistical test.

## Exercise

Add three test questions of your own to `data/extra_questions.txt` (one per line) and run it again. Does the fine-tuned model still answer in one short line on questions it never saw?

## Notes

- The model, the pinned library versions and the prompt format match Episode 11. The fine-tuned version gets no system message, like in training (Qwen's template adds its default one).
- The adapter is not merged into the model here. The timing of the fine-tuned version includes the small extra work of the adapter.
- The first answer is a warm-up and is not counted.
- Greedy decoding gives the same answer every time, so a second run repeats the first. The seconds change a little from run to run.
