# Dataset card: chicken-road-45

A tiny chat-style dataset for the course's fine-tuning episodes (Modal Tutorial #9 to #12).

## What it is

- **45 examples** in JSONL, one JSON object per line: `id`, `messages`, and sometimes `group` or `split` (a `user` question and an `assistant` answer).
- **Task:** answer a question about a chicken crossing the road with **one short, funny line** (wordplay, absurd logic, a little sarcasm). Answers are 2 to 13 words.
- **Splits:** 35 train, 5 validation, 5 test, made by `split_dataset.py`. The 5 test questions (ids `T007`, `T011`, `T012`, `T015`, `T018`) were picked by hand and are marked `"split": "test"`. The 5 validation examples are chosen at random with a fixed seed. Two near-identical jokes (`group: "twice"`) are kept in the same split.
- The classic question "Why did the chicken cross the road?" is **not** in the dataset. The course uses it as an unseen demo question.

## How it was made

- Examples 001 to 040 were written by the course author. The five test examples (`T…`): the questions come from the author's list, and their reference answers were drafted with an AI assistant (Claude) and are pending the author's review. No text was copied from books or websites.
- Checked by `validate_dataset.py`: valid JSON, user and assistant turns, one-line answers, no duplicate or leaked questions or answers.

## Intended use

Teaching: to show how a dataset is built and checked, and to see a style change (short, funny one-liners) after fine-tuning a small model in Episodes 11 and 12.

## Not intended for

Any real application. 45 examples can change a model's **style**. They cannot teach it new facts or skills, and 5 test examples cannot measure quality reliably. Whether an answer is funny is a human judgment: a script can measure length and format, not humor.

## Known limits

- One author, one sense of humor, one topic. A fine-tuned model may turn every question into a chicken joke.
- English only.
- Several jokes follow the same pattern ("Why did the chicken cross the road with X?"). The model may learn the pattern more than the humor.

## License

**MIT**, the same license as the course code (see `LICENSE` at the top of the repository). You may use, copy, modify and share this dataset, including commercially, as long as you keep the copyright notice. The dataset has no warranty. This covers the data files only, not the companion book.

## Changes

Version 1 (45 examples). When you add examples, keep `data/split_assignment.json` so the test set stays untouched.
