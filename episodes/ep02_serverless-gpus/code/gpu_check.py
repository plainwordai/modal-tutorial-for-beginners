"""Episode 2: ask for a GPU and look at it.

Run it with:  modal run gpu_check.py
This asks Modal for a GPU for a few seconds, so it uses a little compute credit.
GPU use may require a payment method on your account (see the chapter).
"""
import subprocess

import modal

app = modal.App("ep02-gpu-check")


@app.function(gpu="T4")  # the gpu argument is all it takes to request one
def show_gpu() -> str:
    """Runs in a container that has a GPU attached."""
    result = subprocess.run(["nvidia-smi"], capture_output=True, text=True, check=True)
    return result.stdout


@app.local_entrypoint()
def main() -> None:
    print(show_gpu.remote())
