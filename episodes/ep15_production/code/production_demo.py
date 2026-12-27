"""Episode 15, part 2: retries, a timeout, a limit on containers and a Secret, on a CPU.

First create a Secret with a made-up value (never put a real key in a course file):

  modal secret create ep15-demo DEMO_KEY=not-a-real-secret

Then:

  modal run production_demo.py            retries: 20 inputs, some calls fail on purpose
  modal run production_demo.py --slow     a call that is too slow: the timeout stops it
  python cleanup_ep15.py                  deletes the Secret
"""
import os
import random

import modal
from modal.exception import FunctionTimeoutError

app = modal.App("ep15-production")


@app.function(
    retries=modal.Retries(max_retries=5, initial_delay=0.5),  # try again, waiting longer each time
    timeout=60,  # seconds for one attempt. The default is 300
    max_containers=5,  # never more than 5 containers at the same time
    secrets=[modal.Secret.from_name("ep15-demo")],  # becomes an environment variable
)
def work(x: int) -> dict:
    if random.random() < 0.3:  # fail on purpose, 3 times out of 10
        print(f"input {x}: failing on purpose")
        raise RuntimeError("simulated failure")
    # Never print a secret. Show only that it exists.
    return {"x": x, "square": x * x, "secret_is_set": bool(os.environ.get("DEMO_KEY"))}


@app.function(timeout=5)
def too_slow(seconds: int) -> str:
    import time

    time.sleep(seconds)
    return "finished"


@app.local_entrypoint()
def main(slow: bool = False):
    if slow:
        try:
            print(too_slow.remote(20))
        except FunctionTimeoutError:
            print("FunctionTimeoutError: the call took longer than the timeout (5 s)")
        return
    results = list(work.map(range(20), return_exceptions=True))
    ok = [r for r in results if not isinstance(r, Exception)]
    print(f"{len(results)} inputs, {len(ok)} results, {len(results) - len(ok)} errors")
    print("secret is set in the container:", all(r["secret_is_set"] for r in ok))
