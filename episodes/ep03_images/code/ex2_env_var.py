"""Exercise 2 solution: set an environment variable in the image.

Run it with:  modal run ex2_env_var.py
Never put secrets in env(). Secrets get their own feature (Chapter 15).
"""
import os

import modal

image = modal.Image.debian_slim().env({"COURSE_NAME": "python-to-ai-production"})

app = modal.App("ep03-env", image=image)


@app.function()
def read_env() -> str:
    return os.environ.get("COURSE_NAME", "not set")


@app.local_entrypoint()
def main() -> None:
    print(read_env.remote())
