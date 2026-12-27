# Episode 1: Run Your First Python Function on Modal

Code for **Modal Tutorial #1: Run Your First Python Function on Modal**.

## Setup

```
python -m venv .venv
source .venv/bin/activate      # Windows: see your Python docs for the activate command
pip install modal
modal setup
```

## Run

Run these from the `code/` folder:

```
modal run hello_modal.py
modal run hello_modal.py --name Michael
```

## Files

| File | Purpose |
|---|---|
| `code/hello_modal.py` | The first Modal app. |
| `code/ex1_summarize.py` | Exercise 1 solution. |
| `code/ex2_shout.py` | Exercise 2 solution. |
| `code/ex3_timeout.py` | Exercise 3 solution. |
| `code/ex4_where_am_i.py` | Exercise 4 solution. |

Try the exercises yourself before you open the solutions.

Never commit your Modal token, a `.env` file, or screenshots of `modal token info`.
