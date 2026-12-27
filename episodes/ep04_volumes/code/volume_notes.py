"""Episode 4: a Volume keeps files between runs.

Run it with:  modal run volume_notes.py
Run it several times. The counter keeps going up because the file lives in
a Volume, not in the container.

Clean up when you are done:  modal volume delete ep04-notes
"""
import modal

app = modal.App("ep04-volume-notes")

# A named Volume. create_if_missing makes it the first time it is used.
vol = modal.Volume.from_name("ep04-notes", create_if_missing=True)

COUNTER = "/data/runs.txt"  # /data is where the Volume is mounted


@app.function(volumes={"/data": vol})
def count_run() -> int:
    try:
        with open(COUNTER) as f:
            runs = int(f.read())
    except FileNotFoundError:
        runs = 0
    runs += 1
    with open(COUNTER, "w") as f:
        f.write(str(runs))
    vol.commit()  # make sure the change is saved before the container exits
    return runs


@app.local_entrypoint()
def main() -> None:
    print(f"This is run number {count_run.remote()}")
