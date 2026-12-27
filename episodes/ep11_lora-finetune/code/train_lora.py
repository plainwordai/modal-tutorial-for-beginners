"""Episode 11: fine-tune Qwen2.5-1.5B-Instruct with LoRA on a Modal GPU.

Step 1 (once): download the base model into a Volume.
  modal run train_lora.py --step download

Step 2: train. A short dry run first (2 steps), then the full run.
  modal run train_lora.py --step train --max-steps 2
  modal run train_lora.py --step train

The adapter and the training log are saved in the Volume "ep11-outputs".

Step 3: copy the training log here and look at the loss curves.
  modal run train_lora.py --step metrics
  python plot_loss.py

Step 4: ask the trained model questions (adapter off, then on).
  modal run train_lora.py --step ask                       the 5 test questions + the classic one
  modal run train_lora.py --step ask --question "Why did the chicken join a band?"
The training data is in data/ next to this file (35 train, 5 validation examples).
data/test.jsonl holds the 5 test questions: the model never trains on them.
"""
import os
import time
from pathlib import Path

import modal

# ---- The base model (same as Episodes 7 and 8) ------------------------------
MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"
REVISION = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
WEIGHTS_DIR = "/weights/qwen2.5-1.5b-instruct"

# ---- The LoRA settings from Episode 10 --------------------------------------
LORA_RANK = 8
LORA_ALPHA = 16  # 2 x rank
LORA_DROPOUT = 0.05
TARGET_MODULES = ["q_proj", "k_proj", "v_proj", "o_proj"]  # the attention grids
EXPECTED_TRAINABLE = 2_179_072  # what lora_params.py printed for these settings

# ---- Training settings ------------------------------------------------------
EPOCHS = 4
BATCH_SIZE = 4
LEARNING_RATE = 2e-4
SEED = 7
ADAPTER_NAME = "chicken-lora"

# The GPU can be changed without editing the file: EP11_GPU=A10G modal run ...
# It must support bf16 (L4, A10G, L40S, A100, H100). A T4 does not.
GPU = os.environ.get("EP11_GPU", "L4")

QUESTION = "Why did the chicken cross the road?"  # not in the training data

# ---- Modal setup ------------------------------------------------------------
download_image = modal.Image.debian_slim(python_version="3.12").pip_install("huggingface_hub==2.8.0")

# Pinned versions: the same code gives the same result next month.
train_image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install(
        "torch==2.15.0",
        "transformers==5.20.2",
        "peft==0.22.0",
        "trl==1.20.0",
        "datasets==5.2.0",
        "accelerate==1.16.0",
    )
    # The training data travels with the code. Keep this line last.
    .add_local_dir(Path(__file__).parent / "data", remote_path="/data")
)

app = modal.App("ep11-lora-finetune")
weights = modal.Volume.from_name("ep11-weights", create_if_missing=True)
outputs = modal.Volume.from_name("ep11-outputs", create_if_missing=True)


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


def run_training(model_dir: str, data_dir: str, out_dir: str, device: str = "cuda", max_steps: int = -1) -> dict:
    """The whole training run. Plain Python: Modal only decides where it runs."""
    import json

    import torch
    from datasets import load_dataset
    from peft import LoraConfig
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from trl import SFTConfig, SFTTrainer

    use_gpu = device == "cuda"
    if use_gpu and not torch.cuda.is_bf16_supported(including_emulation=False):
        raise RuntimeError("This GPU has no bf16. Use L4, A10G, L40S, A100 or H100 (EP11_GPU=...).")
    dtype = torch.bfloat16 if use_gpu else torch.float32

    tokenizer = AutoTokenizer.from_pretrained(model_dir)
    model = AutoModelForCausalLM.from_pretrained(model_dir, dtype=dtype)

    # 1. The data: our rows are {"id", "messages": [user, assistant]}.
    #    Split each row into a prompt and a completion, so the loss is
    #    computed on the answer only, not on the question.
    def to_prompt_completion(row):
        return {"prompt": row["messages"][:1], "completion": row["messages"][1:]}

    def load(name):
        ds = load_dataset("json", data_files=f"{data_dir}/{name}.jsonl", split="train")
        return ds.map(to_prompt_completion, remove_columns=ds.column_names)

    train_ds, val_ds = load("train"), load("validation")

    # 2. The LoRA settings.
    lora = LoraConfig(
        r=LORA_RANK,
        lora_alpha=LORA_ALPHA,
        lora_dropout=LORA_DROPOUT,
        target_modules=TARGET_MODULES,
        task_type="CAUSAL_LM",
    )

    # 3. The training settings.
    config = SFTConfig(
        output_dir=f"{out_dir}/run",
        num_train_epochs=EPOCHS,
        max_steps=max_steps,
        per_device_train_batch_size=BATCH_SIZE,
        per_device_eval_batch_size=BATCH_SIZE,
        learning_rate=LEARNING_RATE,
        warmup_steps=0.1,  # a float below 1 means this share of all steps
        lr_scheduler_type="linear",
        logging_steps=1,
        eval_strategy="steps",
        eval_steps=3,
        save_strategy="no",  # we save the adapter ourselves at the end
        bf16=use_gpu,
        use_cpu=not use_gpu,
        seed=SEED,
        report_to="none",
    )
    trainer = SFTTrainer(
        model=model,
        args=config,
        train_dataset=train_ds,
        eval_dataset=val_ds,
        processing_class=tokenizer,
        peft_config=lora,
    )

    trainable = sum(p.numel() for p in trainer.model.parameters() if p.requires_grad)
    total = sum(p.numel() for p in trainer.model.parameters())
    print(f"trainable numbers: {trainable:,} of {total:,} ({100 * trainable / total:.3f}%)")
    print(f"expected from lora_params.py: {EXPECTED_TRAINABLE:,} -> {'match' if trainable == EXPECTED_TRAINABLE else 'DIFFERENT'}")

    # 4. Train.
    start = time.time()
    trainer.train()
    train_seconds = time.time() - start
    final_eval = trainer.evaluate()

    # 5. Save only the adapter (a few MB), not the whole model.
    adapter_dir = f"{out_dir}/{ADAPTER_NAME}"
    trainer.model.save_pretrained(adapter_dir)

    # 6. One quick look: the same question with the adapter off and on.
    def answer() -> str:
        text = tokenizer.apply_chat_template(
            [{"role": "user", "content": QUESTION}], tokenize=False, add_generation_prompt=True
        )
        inputs = tokenizer(text, return_tensors="pt").to(trainer.model.device)
        trainer.model.eval()
        with torch.no_grad():
            out = trainer.model.generate(**inputs, max_new_tokens=60, do_sample=False)
        return tokenizer.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()

    with trainer.model.disable_adapter():
        before = answer()
    after = answer()

    result = {
        "trainable_numbers": trainable,
        "total_numbers": total,
        "train_seconds": round(train_seconds, 1),
        "steps": trainer.state.global_step,
        "final_eval_loss": final_eval.get("eval_loss"),
        "peak_gpu_memory_gib": round(torch.cuda.max_memory_allocated() / 2**30, 2) if use_gpu else None,
        "question": QUESTION,
        "answer_adapter_off": before,
        "answer_adapter_on": after,
        "log_history": trainer.state.log_history,
    }
    with open(f"{adapter_dir}/metrics.json", "w") as f:
        json.dump(result, f, indent=2)

    print(f"steps: {result['steps']}   train time: {result['train_seconds']} s   final eval loss: {result['final_eval_loss']}")
    print(f"peak GPU memory: {result['peak_gpu_memory_gib']} GiB")
    print(f"Q: {QUESTION}\n  adapter off: {before}\n  adapter on:  {after}")
    return result


@app.function(
    image=train_image,
    gpu=GPU,
    volumes={"/weights": weights, "/outputs": outputs},
    timeout=3600,  # seconds. The run stops here even if training has not finished.
)
def train(max_steps: int = -1) -> dict:
    result = run_training(WEIGHTS_DIR, "/data", "/outputs", device="cuda", max_steps=max_steps)
    outputs.commit()  # make the adapter visible outside this container
    return {k: v for k, v in result.items() if k != "log_history"}


def run_ask(model_dir: str, adapter_dir: str, questions: list, device: str = "cuda") -> list:
    """Answer each question with the adapter off, then on. Same prompt format as training."""
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    dtype = torch.bfloat16 if device == "cuda" else torch.float32
    tokenizer = AutoTokenizer.from_pretrained(model_dir)
    base = AutoModelForCausalLM.from_pretrained(model_dir, dtype=dtype).to(device)
    model = PeftModel.from_pretrained(base, adapter_dir).eval()

    def answer(question: str) -> str:
        text = tokenizer.apply_chat_template(
            [{"role": "user", "content": question}], tokenize=False, add_generation_prompt=True
        )
        inputs = tokenizer(text, return_tensors="pt").to(device)
        with torch.no_grad():
            out = model.generate(**inputs, max_new_tokens=60, do_sample=False)
        return tokenizer.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()

    results = []
    for q in questions:
        with model.disable_adapter():
            before = answer(q)
        results.append({"question": q, "adapter_off": before, "adapter_on": answer(q)})
    return results


@app.function(image=train_image, gpu=GPU, volumes={"/weights": weights, "/outputs": outputs}, timeout=1200)
def ask(questions: list) -> list:
    return run_ask(WEIGHTS_DIR, f"/outputs/{ADAPTER_NAME}", questions, device="cuda")


@app.function(volumes={"/outputs": outputs})
def read_metrics() -> str:
    return Path(f"/outputs/{ADAPTER_NAME}/metrics.json").read_text()


@app.local_entrypoint()
def main(step: str = "train", max_steps: int = -1, question: str = ""):
    if step == "download":
        print(download_weights.remote())
    elif step == "train":
        print(train.remote(max_steps=max_steps))
    elif step == "metrics":
        # Copy the training log from the Volume to this folder, then: python plot_loss.py
        Path("metrics.json").write_text(read_metrics.remote())
        print("saved metrics.json")
    elif step == "ask":
        # One question from --question, or the 5 test questions plus the classic one.
        references = {}
        if question:
            questions = [question]
        else:
            import json

            rows = [json.loads(line) for line in (Path(__file__).parent / "data" / "test.jsonl").read_text().splitlines() if line.strip()]
            references = {r["messages"][0]["content"]: r["messages"][1]["content"] for r in rows}
            questions = list(references) + [QUESTION]
        for r in ask.remote(questions):
            print(f"\nQ: {r['question']}")
            if r["question"] in references:
                print(f"  reference:   {references[r['question']]}")
            print(f"  adapter off: {r['adapter_off']}")
            print(f"  adapter on:  {r['adapter_on']}")
    else:
        raise SystemExit("--step must be download, train, metrics or ask")
