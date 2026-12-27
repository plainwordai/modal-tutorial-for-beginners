"""Episode 7: run an open language model on a cloud GPU and generate text.

Run it from this folder, with your virtual environment active:

  modal run llm.py
  modal run llm.py --prompt "Write a haiku about clouds." --max-tokens 60
  modal run llm.py --temperatures "0,1.0"      (compare two temperatures)

What it does:
  1. Downloads the model files once into a Modal Volume (on a CPU, no GPU).
  2. Starts a GPU container that loads the model from the Volume.
  3. Prints how much GPU memory the model uses, next to the rule of thumb
     (number of parameters x bytes per parameter).
  4. Generates text for your prompt, once per temperature you ask for.

Clean up when you are done:  python cleanup_ep07.py
"""
import os
import time

import modal

# --- settings -------------------------------------------------------------
MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"  # Apache 2.0, no token needed
REVISION = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"  # pins the exact files
WEIGHTS_DIR = "/weights/qwen2.5-1.5b-instruct"

GPU = os.environ.get("EP07_GPU", "T4")

# --- image, app, Volume ---------------------------------------------------
image = modal.Image.debian_slim().pip_install(
    "torch==2.12.1",
    "transformers==5.20.2",
    "huggingface_hub==2.8.0",
)

app = modal.App("ep07-llm", image=image)

weights = modal.Volume.from_name("ep07-weights", create_if_missing=True)

with image.imports():
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer


def generate_text(model, tokenizer, prompt, max_new_tokens, temperature, seed, device):
    """Plain function: a prompt in, generated text out. Works on CPU too."""
    messages = [{"role": "user", "content": prompt}]
    text = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True
    )
    inputs = tokenizer(text, return_tensors="pt").to(device)
    if seed >= 0:
        torch.manual_seed(seed)
    options = {"max_new_tokens": max_new_tokens}
    if temperature > 0:
        options.update(do_sample=True, temperature=temperature, top_p=0.95, top_k=0)
    else:
        options.update(do_sample=False)  # temperature 0: always the likeliest token
    with torch.inference_mode():
        output = model.generate(**inputs, **options)
    new_ids = output[0][inputs["input_ids"].shape[1]:]
    return {
        "text": tokenizer.decode(new_ids, skip_special_tokens=True),
        "prompt_tokens": int(inputs["input_ids"].shape[1]),
        "new_tokens": int(new_ids.shape[0]),
    }


# --- step 1: download the weights once (CPU only) --------------------------
@app.function(volumes={"/weights": weights}, timeout=1800)
def download_weights() -> str:
    from huggingface_hub import snapshot_download

    start = time.time()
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
    size = os.path.getsize(f"{WEIGHTS_DIR}/model.safetensors") / 1e9
    return f"downloaded {size:.2f} GB in {time.time() - start:.1f}s"


# --- step 2: the GPU class -------------------------------------------------
@app.cls(gpu=GPU, volumes={"/weights": weights})
class Chat:
    @modal.enter()
    def load(self):
        """Runs once when a container starts, not on every call."""
        if not torch.cuda.is_available():
            raise RuntimeError("No GPU in this container. Is gpu= set on the class?")
        start = time.time()
        self.tokenizer = AutoTokenizer.from_pretrained(WEIGHTS_DIR)
        self.model = AutoModelForCausalLM.from_pretrained(
            WEIGHTS_DIR, dtype=torch.float16
        ).to("cuda").eval()
        print(f"model loaded in {time.time() - start:.1f}s")

    @modal.method()
    def info(self) -> dict:
        props = torch.cuda.get_device_properties(0)
        params = sum(p.numel() for p in self.model.parameters())
        return {
            "gpu": f"{props.name}, {props.total_memory // 2**20} MiB",
            "parameters": params,
            "weights_mib": torch.cuda.memory_allocated() / 2**20,
            "rule_of_thumb_mib": params * 2 / 2**20,  # 2 bytes per parameter (16 bits)
        }

    @modal.method()
    def generate(self, prompt: str, max_new_tokens: int = 80,
                 temperature: float = 0.7, seed: int = -1) -> dict:
        torch.cuda.reset_peak_memory_stats()
        start = time.time()
        result = generate_text(self.model, self.tokenizer, prompt,
                               max_new_tokens, temperature, seed, "cuda")
        torch.cuda.synchronize()
        result["seconds"] = time.time() - start
        result["peak_mib"] = torch.cuda.max_memory_allocated() / 2**20
        return result


# --- step 3: run it from your computer ------------------------------------
@app.local_entrypoint()
def main(
    prompt: str = "Explain what a GPU is, in two sentences.",
    max_tokens: int = 80,
    temperatures: str = "0.7",
    seed: int = -1,
):
    temps = [float(t) for t in temperatures.split(",") if t.strip()]

    print("weights:", download_weights.remote())

    # The first call to the class starts a GPU container and loads the model.
    chat = Chat()
    start = time.time()
    info = chat.info.remote()
    print(f"GPU: {info['gpu']}  (first call, with container start: {time.time() - start:.1f}s)")
    print(f"parameters: {info['parameters'] / 1e9:.2f} billion")
    print(f"weights in GPU memory: {info['weights_mib']:.0f} MiB")
    print(f"rule of thumb (parameters x 2 bytes): {info['rule_of_thumb_mib']:.0f} MiB")

    print(f"\nprompt: {prompt}")
    for t in temps:
        start = time.time()
        out = chat.generate.remote(prompt, max_tokens, t, seed)
        wall = time.time() - start
        print(f"\n--- temperature {t} ---")
        print(out["text"].strip())
        print(
            f"[{out['prompt_tokens']} prompt tokens, {out['new_tokens']} new tokens, "
            f"{out['new_tokens'] / out['seconds']:.0f} tokens/s on the GPU, "
            f"peak memory {out['peak_mib']:.0f} MiB, {wall:.2f}s as seen from here]"
        )
