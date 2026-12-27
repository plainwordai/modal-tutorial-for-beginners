"""Exercise 1 solution: download a small file once and cache it in a Volume.

Run it with:  modal run ex1_cache_download.py
The first run downloads the file. The second run finds it in the Volume and
skips the download.

Clean up when you are done:  modal volume delete ep04-cache
"""
import os
import time
import urllib.request

import modal

app = modal.App("ep04-cache-download")

vol = modal.Volume.from_name("ep04-cache", create_if_missing=True)

URL = "https://example.com"
PATH = "/cache/example.html"


@app.function(volumes={"/cache": vol})
def get_page() -> str:
    start = time.time()
    if os.path.exists(PATH):
        source = "cached in the Volume"
    else:
        with urllib.request.urlopen(URL, timeout=30) as response:
            data = response.read()
        with open(PATH, "wb") as f:
            f.write(data)
        vol.commit()
        source = "downloaded now"
    size = os.path.getsize(PATH)
    return f"{source}: {size} bytes in {time.time() - start:.2f}s"


@app.local_entrypoint()
def main() -> None:
    print(get_page.remote())
