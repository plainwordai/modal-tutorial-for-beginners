"""Episode 8: an OpenAI-compatible LLM API on a cloud GPU, served by vLLM.

Step 1 (once): download the model weights into a Volume.
  modal run vllm_server.py

Step 2: start the server and test it (a temporary URL, stops with Ctrl-C).
  modal serve vllm_server.py

Or deploy it (stays up until you stop it):
  modal deploy vllm_server.py

The server needs a proxy token, like Episode 6. See README.md.
"""
import os
import subprocess

import modal

MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"
REVISION = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
WEIGHTS_DIR = "/weights/qwen2.5-1.5b-instruct"
SERVED_NAME = "qwen2.5-1.5b-instruct"

# The GPU can be changed without editing the file: EP08_GPU=L4 modal serve ...
GPU = os.environ.get("EP08_GPU", "L4")
# The longest prompt + answer the server accepts, in tokens. Smaller = less memory for the KV cache.
MAX_LEN = int(os.environ.get("EP08_MAX_LEN", "4096"))
# 1 = skip compilation: starts faster, serves a bit slower. 0 = compile (longer start, faster serving).
FAST_BOOT = os.environ.get("EP08_FAST_BOOT", "1") == "1"

PORT = 8000

# A small image only for downloading: no vLLM needed.
download_image = modal.Image.debian_slim().pip_install("huggingface_hub==2.8.0")

# The serving image. vLLM brings its own PyTorch.
vllm_image = modal.Image.debian_slim().pip_install(
    "vllm==0.35.0",
    "transformers==5.20.2",
    "huggingface_hub==2.8.0",
)

app = modal.App("ep08-vllm-api")
weights = modal.Volume.from_name("ep08-weights", create_if_missing=True)


@app.function(image=download_image, volumes={"/weights": weights}, timeout=1800)
def download_weights() -> str:
    from huggingface_hub import snapshot_download

    if os.path.exists(f"{WEIGHTS_DIR}/model.safetensors"):
        return "weights already in the Volume"
    snapshot_download(
        MODEL_ID,
        revision=REVISION,
        local_dir=WEIGHTS_DIR,
        allow_patterns=[
            "config.json",
            "generation_config.json",
            "merges.txt",
            "tokenizer.json",
            "tokenizer_config.json",
            "vocab.json",
            "model.safetensors",
        ],
    )
    weights.commit()
    return "weights downloaded"


# A Server runs a real HTTP server that you start yourself in @modal.enter().
# By default Modal checks a proxy token before a request reaches it (401 without one).
@app.server(
    image=vllm_image,
    gpu=GPU,
    volumes={"/weights": weights},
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
            "--served-model-name", SERVED_NAME,
            "--host", "0.0.0.0",
            "--port", str(PORT),
            "--max-model-len", str(MAX_LEN),
            "--dtype", "float16",
        ]
        cmd.append("--enforce-eager" if FAST_BOOT else "--no-enforce-eager")
        print("starting:", " ".join(cmd))
        self.process = subprocess.Popen(cmd)

    @modal.exit()
    def stop(self):
        self.process.terminate()


@app.local_entrypoint()
def main():
    print(download_weights.remote())
