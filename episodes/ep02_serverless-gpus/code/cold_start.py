"""Episode 2: see a cold start and a warm call.

Run it with:  modal run cold_start.py
Runs on a small CPU container for a few seconds.
"""
import time

import modal

app = modal.App("ep02-cold-start")


@app.function()
def ping() -> float:
    """Return the time (seconds since 1970) when the container ran this call."""
    return time.time()


@app.local_entrypoint()
def main(calls: int = 3) -> None:
    for i in range(1, calls + 1):
        start = time.time()
        ping.remote()
        elapsed = time.time() - start
        label = "first call (may include a cold start)" if i == 1 else "next call (container already warm)"
        print(f"call {i}: {elapsed:.2f}s  {label}")
