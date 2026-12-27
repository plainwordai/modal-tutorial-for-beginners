"""Exercise 3 solution: build an image from a requirements file.

Run it from this folder:  modal run ex3_requirements.py
"""
from pathlib import Path

import modal

REQS = Path(__file__).parent / "requirements-ep03.txt"

image = modal.Image.debian_slim().pip_install_from_requirements(str(REQS))

app = modal.App("ep03-requirements", image=image)


@app.function()
def versions() -> dict:
    import numpy as np
    import pandas as pd

    return {"pandas": pd.__version__, "numpy": np.__version__}


@app.local_entrypoint()
def main() -> None:
    print(versions.remote())
