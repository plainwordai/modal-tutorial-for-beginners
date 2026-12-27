"""Exercise 3 solution: set a timeout and see what a failure looks like."""
import time

import modal

app = modal.App("ep01-timeout")


@app.function(timeout=10)  # seconds; check the docs for the allowed range
def slow(seconds: int) -> str:
    time.sleep(seconds)
    return f"slept {seconds}s"


@app.local_entrypoint()
def main(seconds: int = 2) -> None:
    print(slow.remote(seconds))
