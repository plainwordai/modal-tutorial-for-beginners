"""Clean up after Episode 15: delete the demo Secret.

Run it from the code/ folder:  python cleanup_ep15.py
Nothing else is left running: both parts of this episode use `modal run` only.
"""
import subprocess

cmd = ["modal", "secret", "delete", "ep15-demo", "--allow-missing", "--yes"]
print("$", " ".join(cmd))
subprocess.run(cmd, check=False)
