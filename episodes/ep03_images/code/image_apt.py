"""Episode 3: add a system package (not a Python package) to an image.

Run it with:  modal run image_apt.py
apt_install installs a Linux package inside the container image.
"""
import subprocess

import modal

image = modal.Image.debian_slim().apt_install("git")

app = modal.App("ep03-image-apt", image=image)


@app.function()
def git_version() -> str:
    result = subprocess.run(["git", "--version"], capture_output=True, text=True, check=True)
    return result.stdout.strip()


@app.local_entrypoint()
def main() -> None:
    print(git_version.remote())
