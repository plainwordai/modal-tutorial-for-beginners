"""Clean up after Episode 11: delete the two Volumes (base model copy and your adapter).

Run it from the code/ folder:  python cleanup_ep11.py
Modal asks you to confirm each deletion.
Keep ep11-outputs if you want to use the adapter in the next episodes.
"""
import subprocess

for cmd in (
    ["modal", "volume", "delete", "ep11-weights", "--allow-missing"],
    ["modal", "volume", "delete", "ep11-outputs", "--allow-missing"],
):
    print("$", " ".join(cmd))
    subprocess.run(cmd, check=False)
