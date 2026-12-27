"""Episode 4: delete the Volumes created in this episode, one by one.

Run it when you have finished the episode (plain Python, not `modal run`):

  python cleanup_volumes.py

It runs the same command you could type yourself, once per Volume:

  modal volume delete ep04-notes
  modal volume delete ep04-cache
  modal volume delete ep04-shared

Modal asks you to confirm each one. Deleting a Volume removes all of its data.
Only these three names are used. If a Volume does not exist it is skipped.
"""
import subprocess
import sys

# Exactly the Volumes the Episode 4 examples create, and nothing else:
#   ep04-notes  <- volume_notes.py
#   ep04-cache  <- ex1_cache_download.py
#   ep04-shared <- ex2_reload.py
VOLUMES = ["ep04-notes", "ep04-cache", "ep04-shared"]

for name in VOLUMES:
    print(f"\n$ modal volume delete {name}")
    subprocess.run([sys.executable, "-m", "modal", "volume", "delete", name, "--allow-missing"])
