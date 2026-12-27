"""Episode 6: classify images on a cloud GPU.

Run it from this folder, with your virtual environment active:

  modal run classify.py
  modal run classify.py --images "images/cat.jpg,my_photo.jpg" --top-k 5

What it does:
  1. Downloads the model weights once into a Modal Volume (on a CPU, no GPU).
  2. Starts a GPU container that loads the model from the Volume.
  3. Sends your image files to it and prints the top predictions.

The first call to the GPU class (the "GPU:" line) includes the container
start and the model load. The image calls after it reuse the warm container.
The timings printed are the wall time as seen from your computer.

Try another GPU:  EP06_GPU=L4 modal run classify.py
No GPU on purpose (shows the error):  EP06_GPU=none modal run classify.py
Clean up when you are done:  python cleanup_ep06.py
"""
import io
import os
import time

import modal

# --- settings -------------------------------------------------------------
MODEL_ID = "microsoft/resnet-50"  # Apache 2.0, trained on ImageNet-1k
REVISION = "34c2154c194f829b11125337b98c8f5f9965ff19"  # pins the exact files
WEIGHTS_DIR = "/weights/resnet-50"

GPU = os.environ.get("EP06_GPU", "T4")
GPU_ARG = None if GPU.lower() == "none" else GPU

# --- image, app, Volume ---------------------------------------------------
image = modal.Image.debian_slim().pip_install(
    "torch==2.12.1",
    "transformers==5.20.2",
    "huggingface_hub==2.8.0",
    "pillow==12.3.0",
)

app = modal.App("ep06-classify", image=image)

weights = modal.Volume.from_name("ep06-weights", create_if_missing=True)

with image.imports():
    import torch
    from PIL import Image as PILImage
    from transformers import AutoImageProcessor, AutoModelForImageClassification


def classify_batch(model, processor, images: list[bytes], top_k: int, device: str):
    """Plain function: image bytes in, top predictions out. Works on CPU too."""
    pictures = [PILImage.open(io.BytesIO(b)).convert("RGB") for b in images]
    inputs = processor(pictures, return_tensors="pt").to(device)
    with torch.inference_mode():
        probs = model(**inputs).logits.softmax(dim=-1)
    top = probs.topk(top_k, dim=-1)
    labels = model.config.id2label
    return [
        [
            {"label": labels[i], "score": round(s, 4)}
            for s, i in zip(scores.tolist(), ids.tolist())
        ]
        for scores, ids in zip(top.values, top.indices)
    ]


# --- step 1: download the weights once (CPU only) --------------------------
@app.function(volumes={"/weights": weights}, timeout=600)
def download_weights() -> str:
    from huggingface_hub import snapshot_download

    start = time.time()
    if os.path.exists(f"{WEIGHTS_DIR}/model.safetensors"):
        return "weights already in the Volume"
    snapshot_download(
        MODEL_ID,
        revision=REVISION,
        local_dir=WEIGHTS_DIR,
        allow_patterns=["config.json", "preprocessor_config.json", "model.safetensors"],
    )
    weights.commit()
    size = os.path.getsize(f"{WEIGHTS_DIR}/model.safetensors") / 1e6
    return f"downloaded {size:.0f} MB in {time.time() - start:.1f}s"


# --- step 2: the GPU class -------------------------------------------------
@app.cls(gpu=GPU_ARG, volumes={"/weights": weights})
class Classifier:
    @modal.enter()
    def load(self):
        """Runs once when a container starts, not on every call."""
        if not torch.cuda.is_available():
            raise RuntimeError("No GPU in this container. Is gpu= set on the class?")
        start = time.time()
        self.processor = AutoImageProcessor.from_pretrained(WEIGHTS_DIR)
        self.model = AutoModelForImageClassification.from_pretrained(WEIGHTS_DIR)
        self.model = self.model.to("cuda").eval()
        print(f"model loaded in {time.time() - start:.1f}s")

    @modal.method()
    def gpu_info(self) -> str:
        props = torch.cuda.get_device_properties(0)
        return f"{props.name}, {props.total_memory // 2**20} MiB"

    @modal.method()
    def predict(self, images: list[bytes], top_k: int = 3):
        return classify_batch(self.model, self.processor, images, top_k, "cuda")


# --- step 3: run it from your computer ------------------------------------
@app.local_entrypoint()
def main(
    images: str = "images/cat.jpg,images/dog.jpg,images/espresso.jpg",
    top_k: int = 3,
    batch: bool = False,
):
    paths = [p.strip() for p in images.split(",") if p.strip()]
    files = [open(p, "rb").read() for p in paths]

    print("weights:", download_weights.remote())

    # The first call to the class starts a GPU container and loads the model,
    # so this call is the cold one. Later calls reuse the warm container.
    clf = Classifier()
    start = time.time()
    info = clf.gpu_info.remote()
    print(f"GPU: {info}  (first call, with container start: {time.time() - start:.1f}s)")

    # One call per image by default. --batch sends all the images in one call.
    groups = [files] if batch else [[f] for f in files]
    names = [paths] if batch else [[p] for p in paths]
    for group, group_names in zip(groups, names):
        start = time.time()
        result = clf.predict.remote(group, top_k)
        seconds = time.time() - start
        print(f"\n{', '.join(group_names)}  ({seconds:.2f}s as seen from here)")
        for name, preds in zip(group_names, result):
            if batch:
                print(f"  {name}")
            for p in preds:
                print(f"  {p['score'] * 100:5.1f}%  {p['label']}")
