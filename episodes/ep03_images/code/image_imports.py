"""Episode 3: import a package that exists only in the image.

Run it with:  modal run image_imports.py
pandas is installed in the image, but may not be on your own computer.
Importing it at the top of the file would fail locally. The image.imports()
block runs the import only where the package is installed.
"""
import modal

image = modal.Image.debian_slim().uv_pip_install("pandas==2.3.3", "numpy==2.3.5")

app = modal.App("ep03-image-imports", image=image)

with image.imports():
    import pandas as pd


@app.function()
def average() -> float:
    df = pd.DataFrame({"x": [1, 2, 3, 4]})
    return float(df["x"].mean())


@app.local_entrypoint()
def main() -> None:
    print(average.remote())
