# Episode 15: Production Best Practices

Code for **Modal Tutorial #15: Production Best Practices**.

Use the same virtual environment as before. Run from the `code/` folder. Nothing here uses a GPU.

| File | Try it |
|---|---|
| `code/audit_course.py` | Optional. `python audit_course.py` checks all the course code against a short checklist. Runs on your laptop: no Modal, no cost |
| `code/production_demo.py` | retries, a timeout, a limit on containers and a Secret, on a CPU (see below) |
| `code/cleanup_ep15.py` | `python cleanup_ep15.py` (run last) deletes the demo Secret |

## Part 1 (optional): audit the course code

```
python audit_course.py
```

It reads every `.py` file in the course and lists, for each Modal function: a GPU or scheduled function with no `timeout`, a GPU function with no `max_containers`, a web endpoint without `requires_proxy_auth=True`, and anything that looks like a key written in the code. Fix what matters for your own apps. Not every finding is a bug: a short test function can use the defaults.

## Part 2 (optional): retries, timeout, container limit, Secret

This part is an optional exercise. The author did not run it on Modal.

First create a Secret with a made-up value. Never put a real key in a course file or a terminal you will share:

```
modal secret create ep15-demo DEMO_KEY=not-a-real-secret
```

Then:

```
modal run production_demo.py          # 20 inputs, some calls fail on purpose, retries run them again
modal run production_demo.py --slow   # a call that is too slow: the timeout stops it
```

## Cleanup, the last step

```
python cleanup_ep15.py
```

Both parts use `modal run`, so no app is left running. Only the Secret has to be deleted.
