# Episode 9: Build a Fine-Tuning Dataset (JSONL)

Code for **Modal Tutorial #9: Build a Fine-Tuning Dataset (JSONL)**.

**Nothing in this episode uses Modal or a GPU.** It is plain Python (standard library only), so it uses no cloud services. Python 3.10 or newer is enough. Run these from the `code/` folder.

| File | What it does |
|---|---|
| `data/all.jsonl` | The 45 examples (one JSON object per line) |
| `split_dataset.py` | Splits `all.jsonl` into `train`, `validation` and `test` files, with a fixed seed |
| `validate_dataset.py` | Checks files before you train on them |
| `dataset_card.md` | A short description of the dataset: what it is, limits, license |

```
python validate_dataset.py data/all.jsonl
python split_dataset.py
python validate_dataset.py data/train.jsonl data/validation.jsonl data/test.jsonl
```

`split_dataset.py` prints `kept the split of 45 existing examples`, because `data/split_assignment.json` (the remembered split) is included. Delete it to create a fresh split from the same seed: the result is identical.

Expected last line of each check: `result:  0 errors`. The validator is 65 lines, so read it. It exits with code 1 when it finds an error, so you can use it in a script or in CI.

## Exercise: add 10 examples and validate

1. Open `data/all.jsonl` and add 10 new lines in the same format. Use new ids (`041` to `050`) and write your own chicken jokes: one short funny line each.
2. Run `python validate_dataset.py data/all.jsonl` and fix every error.
3. Run `python split_dataset.py`. It says how many examples kept their split and how many are new. The old examples never move, so the test set stays untouched.

## Notes

- All 45 examples are original, written for this course. The five test answers (ids starting with `T`) were drafted with an AI assistant; see `dataset_card.md`. The dataset is MIT-licensed like the code (see `LICENSE` and `dataset_card.md`).
- Never put real customer data, secrets or personal information in a training file.
