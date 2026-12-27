"""Episode 3: build your own image with pinned Python packages.

Run it with:  modal run image_pandas.py
The first run builds the image, which takes longer. Run it again to see the
cached image reused.
"""
import modal

# An image is a recipe. Each method adds one layer to it.
image = modal.Image.debian_slim().uv_pip_install(
    "pandas==2.3.3",
    "numpy==2.3.5",
)

app = modal.App("ep03-image-pandas", image=image)


@app.function()
def summarize_sales() -> dict:
    # Import inside the function: pandas is installed in the image, not
    # necessarily on your own computer.
    import pandas as pd

    df = pd.DataFrame({"item": ["a", "b", "c", "d"], "sales": [120, 80, 200, 50]})
    return {
        "pandas_version": pd.__version__,
        "total": int(df["sales"].sum()),
        "best_item": df.loc[df["sales"].idxmax(), "item"],
    }


@app.local_entrypoint()
def main() -> None:
    print(summarize_sales.remote())
