"""Episode 13, option B: serve ONLY the fine-tuned model.

serve_lora.py serves the base model and the adapter side by side (good for comparing).
Here the adapter is merged into the base weights once, and the server has a single
model: "chicken-lora". There is no base model on this server to call.

Step 1 (once): merge the adapter into the base weights. Runs on a CPU, saves ~3 GB
into the Volume "ep13-merged".
  modal run serve_merged.py

Step 2: start the server (a temporary URL, stops with Ctrl-C), or deploy it.
  modal serve serve_merged.py
  modal deploy serve_merged.py

It reuses the Episode 11 Volumes (the base model and the adapter) and, like Episode 8,
a request needs a proxy token. See README.md.
"""
import os
import subprocess

import modal

MERGED_NAME = "chicken-lora"  # the only model name a client can use
WEIGHTS_DIR = "/weights/qwen2.5-1.5b-instruct"
ADAPTER_DIR = "/outputs/chicken-lora"
MERGED_DIR = "/merged/chicken-lora"

# The GPU can be changed without editing the file: EP13_GPU=L4 modal serve ...
GPU = os.environ.get("EP13_GPU", "L4")
MAX_LEN = int(os.environ.get("EP13_MAX_LEN", "2048"))
PORT = 8000

# The merge needs no GPU: same pinned versions as Episode 12.
merge_image = modal.Image.debian_slim(python_version="3.12").pip_install(
    "torch==2.15.0",
    "transformers==5.20.2",
    "peft==0.22.0",
    "accelerate==1.16.0",
)
# The serving image, the same as serve_lora.py.
vllm_image = modal.Image.debian_slim().pip_install(
    "vllm==0.35.0",
    "transformers==5.20.2",
    "huggingface_hub==2.8.0",
)

app = modal.App("ep13-serve-merged")
weights = modal.Volume.from_name("ep11-weights")
outputs = modal.Volume.from_name("ep11-outputs")
merged = modal.Volume.from_name("ep13-merged", create_if_missing=True)


def run_merge(model_dir: str, adapter_dir: str, out_dir: str, dtype_name: str = "bfloat16") -> str:
    """Add the adapter into the base weights and save a normal model (plain Python, no Modal)."""
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    dtype = getattr(torch, dtype_name)
    model = AutoModelForCausalLM.from_pretrained(model_dir, dtype=dtype)
    model = PeftModel.from_pretrained(model, adapter_dir)
    model = model.merge_and_unload()  # the adapter numbers are added into the weights
    model.save_pretrained(out_dir, safe_serialization=True)
    AutoTokenizer.from_pretrained(model_dir).save_pretrained(out_dir)
    return out_dir


@app.function(
    image=merge_image,
    cpu=4,
    memory=16384,
    volumes={"/weights": weights, "/outputs": outputs, "/merged": merged},
    timeout=1800,
)
def merge() -> str:
    if os.path.exists(f"{MERGED_DIR}/model.safetensors"):
        return "merged model already in the Volume"
    run_merge(WEIGHTS_DIR, ADAPTER_DIR, MERGED_DIR)
    merged.commit()
    return "merged model saved: " + ", ".join(sorted(os.listdir(MERGED_DIR)))


# Modal checks the proxy token before a request reaches this server (401 without one).
@app.server(
    image=vllm_image,
    gpu=GPU,
    volumes={"/merged": merged},
    port=PORT,
    startup_timeout=600,
    scaledown_window=120,
    target_concurrency=16,
)
class Server:
    @modal.enter()
    def start(self):
        cmd = [
            "vllm", "serve", MERGED_DIR,
            "--served-model-name", MERGED_NAME,  # the only model on this server
            "--host", "0.0.0.0",
            "--port", str(PORT),
            "--max-model-len", str(MAX_LEN),
            "--dtype", "float16",
            "--enforce-eager",
            # No --enable-lora here: the adapter is already inside the weights.
        ]
        print("starting:", " ".join(cmd))
        self.process = subprocess.Popen(cmd)

    @modal.exit()
    def stop(self):
        self.process.terminate()


@app.local_entrypoint()
def main():
    print(merge.remote())
