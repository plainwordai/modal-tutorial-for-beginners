# Episode 7: Run an Open LLM on a Cloud GPU

Code for **Modal Tutorial #7: Run an Open LLM on a Cloud GPU**.

Use the same virtual environment as before (activate it, `modal` installed, `modal setup` done). Run these from the `code/` folder.

**`llm.py` uses a GPU, which is billed per second while a container runs.** The first run also builds a large image and downloads about 3 GB of model files. Check Modal's pricing page and your usage page first. A normal run should keep a GPU container busy for about one to two minutes. You need no GPU, PyTorch or Hugging Face account on your own computer.

| File | Try it |
|---|---|
| `code/tokenizer_demo.py` | `modal run tokenizer_demo.py` shows how text becomes tokens (CPU only, no GPU) |
| `code/tokenizer_demo.py` | `modal run tokenizer_demo.py --text "Your own sentence."` |
| `code/llm.py` | `modal run llm.py` downloads the weights once, loads the model on a GPU and answers a prompt |
| `code/llm.py` | `modal run llm.py --prompt "Write a haiku about clouds." --max-tokens 60` |
| `code/llm.py` | `modal run llm.py --temperatures "0,1.0"` compares two temperatures (add `--seed 1` to repeat a sampled answer) |
| `code/cleanup_ep07.py` | `python cleanup_ep07.py` (run last) |

Another GPU: `EP07_GPU=L4 modal run llm.py`. For the memory estimate in the chapter, use `python ../../ep02_serverless-gpus/code/vram_estimate.py 1.54`.

**Cleanup, the last step.** The weights are cached in a Volume named `ep07-weights` (about 3 GB). When you have finished, run `modal volume delete ep07-weights` yourself, or run `python cleanup_ep07.py`. Modal asks you to confirm. If you run `modal volume list`, remember that in a shared workspace it shows everyone's Volumes. Delete only yours.

**Model.** `Qwen/Qwen2.5-1.5B-Instruct` (revision pinned in the code), Apache 2.0 license on its Hugging Face model card, not gated (no token needed). Check the license for any model you use yourself. For a gated model you would need a Hugging Face token, kept in a Modal Secret and never in a file in this repository.

Never commit your Modal token, a Hugging Face token, a `.env` file, or screenshots of `modal token info`.
