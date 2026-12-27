"""Episode 7: remove what this episode created.

Run it when you have finished the episode (plain Python, not `modal run`):

  python cleanup_ep07.py

It runs the same command you could type yourself:

  modal volume delete ep07-weights

Modal asks you to confirm. Deleting the Volume removes the cached model files
(about 3 GB), so the next run downloads them again. The apps of this episode
end by themselves. Only this one name is used.
"""
import subprocess
import sys

subprocess.run([sys.executable, "-m", "modal", "volume", "delete", "ep07-weights", "--allow-missing"])
