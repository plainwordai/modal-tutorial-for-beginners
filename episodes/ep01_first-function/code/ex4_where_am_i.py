"""Exercise 4 solution: prove the function runs somewhere else."""
import platform

import modal

app = modal.App("ep01-where-am-i")


@app.function()
def where_am_i() -> str:
    return f"{platform.node()} | {platform.system()} {platform.machine()}"


@app.local_entrypoint()
def main() -> None:
    print("local :", where_am_i.local())   # runs on your machine
    print("remote:", where_am_i.remote())  # runs in a Modal container
