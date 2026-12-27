"""Episode 6: remove what this episode created, one command at a time.

Run it when you have finished the episode (plain Python, not `modal run`):

  python cleanup_ep06.py

It runs the same commands you could type yourself:

  modal app stop ep06-classify-api
  modal volume delete ep06-weights

An app that is not running gives a message you can ignore. Modal asks you to
confirm the Volume delete. Deleting the Volume removes the cached weights, so
the next run downloads them again. Only these two names are used.
"""
import subprocess
import sys

COMMANDS = [
    ["app", "stop", "ep06-classify-api"],
    ["volume", "delete", "ep06-weights", "--allow-missing"],
]

for args in COMMANDS:
    print("\n$ modal " + " ".join(args))
    subprocess.run([sys.executable, "-m", "modal", *args])
