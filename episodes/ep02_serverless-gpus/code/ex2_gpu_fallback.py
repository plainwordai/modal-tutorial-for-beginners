"""Exercise 2 solution: accept more than one GPU type with a fallback list.

Run it with:  modal run ex2_gpu_fallback.py
Modal tries the first type, then the next one if the first is not available.
"""
import subprocess

import modal

app = modal.App("ep02-gpu-fallback")


@app.function(gpu=["L4", "T4"])  # preferred first, then fallback
def gpu_name() -> str:
    out = subprocess.run(
        ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
        capture_output=True, text=True, check=True,
    )
    return out.stdout.strip()


@app.local_entrypoint()
def main() -> None:
    print("Got:", gpu_name.remote())
