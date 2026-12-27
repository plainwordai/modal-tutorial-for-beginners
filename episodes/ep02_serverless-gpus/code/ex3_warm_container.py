"""Exercise 3 solution: keep a container warm for a short time.

Run it with:  modal run ex3_warm_container.py
scaledown_window is how many seconds an idle container stays up before it is
shut down. The docs give the allowed range (check them for the current one).
"""
import time

import modal

app = modal.App("ep02-warm")


@app.function(scaledown_window=30)
def ping() -> str:
    return "pong"


@app.local_entrypoint()
def main(pause: int = 10) -> None:
    for i in (1, 2):
        start = time.time()
        ping.remote()
        print(f"call {i}: {time.time() - start:.2f}s")
        if i == 1:
            print(f"waiting {pause}s ...")
            time.sleep(pause)
