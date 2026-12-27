# Episode 3: Images and Reproducible Environments

Code for **Modal Tutorial #3: Images and Reproducible Environments**.

Use the same virtual environment as before (activate it, `modal` installed, `modal setup` done). Run these from the `code/` folder. The first run of each file builds an image, which takes longer, and every run is billed compute. Check your usage page afterwards.

| File | Run |
|---|---|
| `code/image_pandas.py` | `modal run image_pandas.py` (run it twice to see the cache) |
| `code/image_apt.py` | `modal run image_apt.py` |
| `code/image_imports.py` | `modal run image_imports.py` |
| `code/ex1_scipy.py` | `modal run ex1_scipy.py` |
| `code/ex2_env_var.py` | `modal run ex2_env_var.py` |
| `code/ex3_requirements.py` | `modal run ex3_requirements.py` (uses `requirements-ep03.txt`) |

Pinned versions in these files were chosen on 2026-12-25. If a build fails, check whether a newer compatible version is needed.

Never commit your Modal token, a `.env` file, or screenshots of `modal token info`. Do not put secrets in an image.
