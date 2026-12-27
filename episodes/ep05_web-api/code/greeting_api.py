"""Episode 5: a POST endpoint with a request model and validation.

Try it:     modal serve greeting_api.py
Deploy it:  modal deploy greeting_api.py
Stop it:    modal app stop ep05-greeting-api   (a deployed app keeps running)

The endpoint needs a proxy token (create one once, see the chapter):
  export PROXY_KEY=wk-...
  export PROXY_SECRET=ws-...

Example call (use the URL Modal prints):

  curl -X POST "<url>" -H "Content-Type: application/json" \
       -H "Modal-Key: $PROXY_KEY" -H "Modal-Secret: $PROXY_SECRET" \
       -d '{"name": "Michael", "excited": true}'
"""
import modal

image = modal.Image.debian_slim().pip_install("fastapi[standard]==0.168.5")

app = modal.App("ep05-greeting-api", image=image)

# pydantic is installed in the image (fastapi brings it). Import it only there,
# so you do not need it on your own computer.
with image.imports():
    from pydantic import BaseModel, Field

    class Greeting(BaseModel):
        name: str = Field(min_length=1, max_length=50)
        excited: bool = False


@app.function()
@modal.fastapi_endpoint(method="POST", requires_proxy_auth=True)
def greet(item: "Greeting") -> dict:
    text = f"Hello, {item.name}"
    text += "!" if item.excited else "."
    return {"message": text}
