"""Episode 1: the smallest useful Modal app.

Run it with:  modal run hello_modal.py
Pass an argument with:  modal run hello_modal.py --name Michael
"""
import modal

app = modal.App("ep01-hello-modal")


@app.function()
def hello(name: str) -> str:
    """Runs in a Modal container, not on your machine."""
    print(f"Hello from the cloud, {name}!")  # appears in your terminal as a log line
    return f"Hello, {name}"


@app.local_entrypoint()
def main(name: str = "world") -> None:
    """Runs on your machine. .remote() sends the call to Modal."""
    result = hello.remote(name)
    print(f"Returned to my laptop: {result}")
