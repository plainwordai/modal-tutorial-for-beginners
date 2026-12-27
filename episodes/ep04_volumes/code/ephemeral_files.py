"""Episode 4: files written inside a container do not survive.

Run it with:  modal run ephemeral_files.py
Run it twice. Each run starts a new container, so the note from the first
run is gone in the second run.
"""
import os

import modal

app = modal.App("ep04-ephemeral")

NOTE = "/tmp/note.txt"  # the container's own disk


@app.function()
def leave_a_note() -> str:
    if os.path.exists(NOTE):
        found = "found the note from an earlier call"
    else:
        found = "no note here"
    with open(NOTE, "w") as f:
        f.write("hello from an earlier call")
    return found


@app.local_entrypoint()
def main() -> None:
    print(leave_a_note.remote())
