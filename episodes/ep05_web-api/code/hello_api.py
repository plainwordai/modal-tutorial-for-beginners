"""Episode 5: turn a function into a web endpoint.

Try it without deploying anything:  modal serve hello_api.py
Modal prints a temporary URL (it contains "-dev"). Open a second terminal.

The endpoint needs a proxy token (create one once, see the chapter):
  export PROXY_KEY=wk-...
  export PROXY_SECRET=ws-...

  curl "<that url>?name=Michael" -H "Modal-Key: $PROXY_KEY" -H "Modal-Secret: $PROXY_SECRET"

Without the token you get a 401.

Stop it with Ctrl-C. The URL stops working when you stop.
"""
import modal

# FastAPI must be installed in the image (not necessarily on your computer).
image = modal.Image.debian_slim().pip_install("fastapi[standard]==0.168.5")

app = modal.App("ep05-hello-api", image=image)


@app.function()
@modal.fastapi_endpoint(requires_proxy_auth=True)  # a GET endpoint, protected by a proxy token. Function parameters become query parameters.
def hello(name: str = "world") -> dict:
    return {"message": f"Hello, {name}!"}
