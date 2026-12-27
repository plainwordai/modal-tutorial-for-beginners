"""Episode 6: the image classifier as a web endpoint (the Episode 5 pattern).

First run classify.py once, so the weights are in the Volume.

The endpoint needs a proxy token. Modal checks the token before your code
runs, and a call without it gets status 401. Create a token once:

  modal workspace proxy-tokens create --name ep06-test

The secret is shown only once. Keep it private, and put the two values in
your terminal for this session only:

  export PROXY_KEY=wk-...
  export PROXY_SECRET=ws-...

Try it:     modal serve classify_api.py
Call it:    python api_client.py "<url>" images/cat.jpg
Stop it:    Ctrl-C (serve), or  modal app stop ep06-classify-api  (if deployed)
Delete the token when you are done:  modal workspace proxy-tokens delete <id>

Every call uses a GPU, and anyone who has the URL AND the token can use it.
Do not leave it deployed.
"""
import base64
import io
import os
import time

import modal

MODEL_ID = "microsoft/resnet-50"
WEIGHTS_DIR = "/weights/resnet-50"

GPU = os.environ.get("EP06_GPU", "T4")

image = modal.Image.debian_slim().pip_install(
    "torch==2.12.1",
    "transformers==5.20.2",
    "huggingface_hub==2.8.0",
    "pillow==12.3.0",
    "fastapi[standard]==0.168.5",
)

app = modal.App("ep06-classify-api", image=image)

# The same Volume that classify.py filled.
weights = modal.Volume.from_name("ep06-weights", create_if_missing=True)

with image.imports():
    import torch
    from fastapi import HTTPException
    from PIL import Image as PILImage
    from pydantic import BaseModel, Field
    from transformers import AutoImageProcessor, AutoModelForImageClassification

    class ImageIn(BaseModel):
        image_base64: str = Field(min_length=1, max_length=7_000_000)  # about 5 MB
        top_k: int = Field(default=3, ge=1, le=10)


@app.cls(gpu=GPU, volumes={"/weights": weights})
class Classifier:
    @modal.enter()
    def load(self):
        self.processor = AutoImageProcessor.from_pretrained(WEIGHTS_DIR)
        model = AutoModelForImageClassification.from_pretrained(WEIGHTS_DIR)
        self.model = model.to("cuda").eval()

    @modal.fastapi_endpoint(method="POST", requires_proxy_auth=True)
    def classify(self, item: "ImageIn") -> dict:
        start = time.time()
        try:
            data = base64.b64decode(item.image_base64, validate=True)
            picture = PILImage.open(io.BytesIO(data)).convert("RGB")
        except Exception:
            raise HTTPException(status_code=400, detail="not a valid image")
        inputs = self.processor(picture, return_tensors="pt").to("cuda")
        with torch.inference_mode():
            probs = self.model(**inputs).logits.softmax(dim=-1)[0]
        scores, ids = probs.topk(item.top_k)
        labels = self.model.config.id2label
        return {
            "predictions": [
                {"label": labels[i], "score": round(s, 4)}
                for s, i in zip(scores.tolist(), ids.tolist())
            ],
            "seconds_on_gpu": round(time.time() - start, 3),
        }
