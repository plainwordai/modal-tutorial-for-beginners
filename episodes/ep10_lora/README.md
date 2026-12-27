# Episode 10: LoRA Explained

Code for **Modal Tutorial #10: LoRA Explained**.

**Nothing in this episode uses Modal or a GPU.** Both scripts are plain Python (standard library only), so they cost nothing to run. Python 3.10 or newer is enough. Run these from the `code/` folder.

| File | What it does |
|---|---|
| `code/lora_params.py` | Counts how many numbers LoRA trains on Qwen2.5-1.5B-Instruct, for a rank and a choice of layers, and prints memory rules of thumb |
| `code/lora_toy.py` | LoRA on a small 64 x 64 matrix, to see that the adapter starts at zero and only A and B change, then how the saving grows up to a real matrix in our model (1%) |

```
python lora_params.py
python lora_params.py --rank 16 --targets all
python lora_toy.py
```

`--targets` is `qv` (only the q and v attention layers), `attention` (q, k, v, o, the default) or `all` (every linear layer).

## Exercise

1. Run `python lora_params.py --rank 16 --targets all`. How many numbers does LoRA train, and what share of the model is that?
2. Run it with `--rank 64 --targets all`. Is that still a small add-on?
3. Run `python lora_toy.py`. Why does the adapter change nothing at step 0?

## Notes

- The model sizes in `lora_params.py` come from the model's `config.json` (`Qwen/Qwen2.5-1.5B-Instruct`, revision pinned in the earlier episodes).
- The memory figures are **rules of thumb**, not measurements (about 2 bytes per number for fp16 weights, 16 bytes per number for full fine-tuning with Adam, 0.5 bytes per number for 4-bit weights). Activations and GPU overhead come on top. Episode 11 measures the real training run.
- We checked the parameter counts against the real PEFT library (0.22.0) on an empty copy of the model. They matched exactly.
