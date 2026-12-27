"""Clean up after Episode 13: stop the server apps and delete the merged-model Volume.

Run it from the code/ folder:  python cleanup_ep13.py
Modal asks you to confirm the Volume deletion.

The two Volumes from Episode 11 (the base model and the adapter) are not touched here:
delete them with cleanup_ep11.py when you no longer need the adapter.
"""
import subprocess

for cmd in (
    ["modal", "app", "stop", "ep13-serve-lora"],
    ["modal", "app", "stop", "ep13-serve-merged"],
    ["modal", "volume", "delete", "ep13-merged", "--allow-missing"],
):
    print("$", " ".join(cmd))
    subprocess.run(cmd, check=False)
