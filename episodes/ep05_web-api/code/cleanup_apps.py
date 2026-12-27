"""Episode 5: stop the apps you deployed in this episode, one by one.

Run it when you have finished the episode (plain Python, not `modal run`):

  python cleanup_apps.py

It runs the same command you could type yourself, once per app:

  modal app stop ep05-greeting-api
  modal app stop ep05-hello-api
  modal app stop ep05-text-stats

Modal asks you to confirm each one. An app that was never deployed (or is
already stopped) gives an error message, which you can ignore.
Only these three names are used.
"""
import subprocess
import sys

# Exactly the apps the Episode 5 examples create, and nothing else:
#   ep05-greeting-api <- greeting_api.py
#   ep05-hello-api    <- hello_api.py
#   ep05-text-stats   <- ex1_text_stats.py
APPS = ["ep05-greeting-api", "ep05-hello-api", "ep05-text-stats"]

for name in APPS:
    print(f"\n$ modal app stop {name}")
    subprocess.run([sys.executable, "-m", "modal", "app", "stop", name])
