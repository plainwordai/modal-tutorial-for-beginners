"""Exercise 2 solution: add a command-line flag.

Run it with:
  modal run ex2_shout.py --name Michael
  modal run ex2_shout.py --name Michael --shout
"""
import modal

app = modal.App("ep01-shout")


@app.function()
def hello(name: str) -> str:
    """Runs in a Modal container, not on your machine."""
    print(f"Hello from the cloud, {name}!")
    return f"Hello, {name}"


@app.local_entrypoint()
def main(name: str = "world", shout: bool = False) -> None:
    """A bool parameter becomes a --shout / --no-shout flag."""
    result = hello.remote(name)
    print(result.upper() if shout else result)
