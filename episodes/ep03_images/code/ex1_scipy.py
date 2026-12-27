"""Exercise 1 solution: an image with a data library, and a function that uses it.

Run it with:  modal run ex1_scipy.py
"""
import modal

image = modal.Image.debian_slim().uv_pip_install("scipy==1.16.3", "numpy==2.3.5")

app = modal.App("ep03-scipy", image=image)


@app.function()
def describe() -> dict:
    import numpy as np
    from scipy import stats

    data = np.array([2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0])
    return {
        "mean": float(data.mean()),
        "std": float(data.std()),
        "median": float(np.median(data)),
        "mode": float(stats.mode(data, keepdims=False).mode),
    }


@app.local_entrypoint()
def main() -> None:
    print(describe.remote())
