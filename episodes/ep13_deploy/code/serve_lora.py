"""Episode 13: serve the fine-tuned model (base model + LoRA adapter) behind a proxy token.

It reuses the two Volumes from Episode 11:
  ep11-weights  the base model
  ep11-outputs  the adapter folder "chicken-lora"

Try it first at a temporary URL (stops with Ctrl-C):
  modal serve serve_lora.py

Then deploy it (stays up until you stop it):
  modal deploy serve_lora.py

Like Episode 8, a request needs a proxy token (Modal checks it before the request
reaches the server). No token, or a wrong one, gets 401. See README.md.
"""
import os
import subprocess

import modal

BASE_NAME = "qwen2.5-1.5b-instruct"  # the name a client uses for the base model
ADAPTER_NAME = "chicken-lora"  # the name a client uses for the fine-tuned model
WEIGHTS_DIR = "/weights/qwen2.5-1.5b-instruct"
ADAPTER_DIR = f"/outputs/{ADAPTER_NAME}"

# The GPU can be changed without editing the file: EP13_GPU=L4 modal serve ...
GPU = os.environ.get("EP13_GPU", "L4")
# The longest prompt + answer the server accepts, in tokens.
MAX_LEN = int(os.environ.get("EP13_MAX_LEN", "2048"))

PORT = 8000

# Same pinned versions as Episode 8. vLLM brings its own PyTorch.
vllm_image = modal.Image.debian_slim().pip_install(
    "vllm==0.35.0",
    "transformers==5.20.2",
    "huggingface_hub==2.8.0",
)

app = modal.App("ep13-serve-lora")
weights = modal.Volume.from_name("ep11-weights")
outputs = modal.Volume.from_name("ep11-outputs")


# Modal checks the proxy token before a request reaches this server (401 without one).
@app.server(
    image=vllm_image,
    gpu=GPU,
    volumes={"/weights": weights, "/outputs": outputs},
    port=PORT,
    startup_timeout=600,  # seconds Modal waits for the server to start listening
    scaledown_window=120,  # seconds with no requests before the container shuts down
    target_concurrency=16,  # requests one container should handle at the same time
)
class Server:
    @modal.enter()
    def start(self):
        cmd = [
            "vllm", "serve", WEIGHTS_DIR,
            "--served-model-name", BASE_NAME,
            "--host", "0.0.0.0",
            "--port", str(PORT),
            "--max-model-len", str(MAX_LEN),
            "--dtype", "float16",
            "--enforce-eager",  # starts faster, serves a bit slower
            # What is new in Episode 13: load the adapter next to the base model.
            # Both are on so that you can compare them. Your app can call only "chicken-lora".
            "--enable-lora",
            "--lora-modules", f"{ADAPTER_NAME}={ADAPTER_DIR}",
            "--max-lora-rank", "8",  # our adapter has rank 8
        ]
        print("starting:", " ".join(cmd))
        self.process = subprocess.Popen(cmd)

    @modal.exit()
    def stop(self):
        self.process.terminate()
