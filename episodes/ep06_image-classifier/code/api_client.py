"""Episode 6: call the classifier endpoint from Python.

Run it on your own computer, with your virtual environment active (it needs
the requests package: pip install requests).

The endpoint needs a proxy token. Put the key and the secret in your terminal
for this session (see classify_api.py for how to create a token):

  export PROXY_KEY=wk-...
  export PROXY_SECRET=ws-...

Then:

  python api_client.py "<url from modal serve>" images/cat.jpg

Without the token the endpoint answers 401, which is what it should do.
"""
import base64
import os
import sys

import requests

url, path = sys.argv[1], sys.argv[2]
with open(path, "rb") as f:
    payload = {"image_base64": base64.b64encode(f.read()).decode(), "top_k": 3}

# Modal checks these two headers before it runs your code.
headers = {}
if os.environ.get("PROXY_KEY") and os.environ.get("PROXY_SECRET"):
    headers = {
        "Modal-Key": os.environ["PROXY_KEY"],
        "Modal-Secret": os.environ["PROXY_SECRET"],
    }
else:
    print("PROXY_KEY and PROXY_SECRET are not set: sending the call without a token.")

# The first call can wait for a GPU container to start, so allow a long timeout.
response = requests.post(url, json=payload, headers=headers, timeout=300)
print("status:", response.status_code)
print(response.text)
