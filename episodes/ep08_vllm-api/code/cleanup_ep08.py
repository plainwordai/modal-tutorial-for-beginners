"""Clean up after Episode 8: stop the server app and delete the weights Volume.

Run it from the code/ folder:  python cleanup_ep08.py
Modal asks you to confirm the Volume deletion.
"""
import subprocess

for cmd in (
    ["modal", "app", "stop", "ep08-vllm-api"],
    ["modal", "volume", "delete", "ep08-weights", "--allow-missing"],
):
    print("$", " ".join(cmd))
    subprocess.run(cmd, check=False)
