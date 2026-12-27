"""Exercise 2 solution: one container writes, another reads, using commit and reload.

Run it with:  modal run ex2_reload.py
Clean up when you are done:  modal volume delete ep04-shared
"""
import modal

app = modal.App("ep04-reload")

vol = modal.Volume.from_name("ep04-shared", create_if_missing=True)


@app.function(volumes={"/data": vol})
def writer(text: str) -> None:
    with open("/data/message.txt", "w") as f:
        f.write(text)
    vol.commit()  # publish the change so other containers can see it


@app.function(volumes={"/data": vol})
def reader() -> str:
    vol.reload()  # fetch the latest committed state
    with open("/data/message.txt") as f:
        return f.read()


@app.local_entrypoint()
def main() -> None:
    writer.remote("written by one container")
    print(reader.remote())
