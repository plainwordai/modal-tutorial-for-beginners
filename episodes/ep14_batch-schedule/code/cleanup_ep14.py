"""Clean up after Episode 14: stop the scheduled app and delete the log Volume.

Run it from the code/ folder:  python cleanup_ep14.py
Modal asks you to confirm the Volume deletion.
"""
import subprocess

for cmd in (
    ["modal", "app", "stop", "ep14-heartbeat"],
    ["modal", "volume", "delete", "ep14-log", "--allow-missing"],
):
    print("$", " ".join(cmd))
    subprocess.run(cmd, check=False)
