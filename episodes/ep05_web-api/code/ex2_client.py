"""Exercise 2 solution: call your endpoint from Python.

Run it on your own computer (it needs the `requests` package: pip install requests).
It reads your proxy token from two environment variables and sends it in the
Modal-Key and Modal-Secret headers:

  export PROXY_KEY=wk-...
  export PROXY_SECRET=ws-...
  python ex2_client.py "<your text-stats url>" "the quick brown fox"
"""
import os
import sys

import requests


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit('usage: python ex2_client.py "<url>" "<text>"')
    url, text = sys.argv[1], sys.argv[2]
    headers = {}
    if os.environ.get("PROXY_KEY") and os.environ.get("PROXY_SECRET"):
        headers = {"Modal-Key": os.environ["PROXY_KEY"], "Modal-Secret": os.environ["PROXY_SECRET"]}
    else:
        print("PROXY_KEY and PROXY_SECRET are not set: the call will probably get a 401.")
    response = requests.post(url, json={"text": text}, headers=headers, timeout=60)
    print("status:", response.status_code)
    print(response.text if response.status_code != 200 else response.json())


if __name__ == "__main__":
    main()
