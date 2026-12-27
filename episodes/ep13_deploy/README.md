# Episode 13: Deploy Your Fine-Tuned Model

Code for **Modal Tutorial #13: Deploy Your Fine-Tuned Model**.

Use the same virtual environment as before. Run from the `code/` folder. You need:

- the two Volumes from Episode 11 (`ep11-weights` with the base model, `ep11-outputs` with the adapter). If you deleted them, run Episode 11 again first;
- the **proxy token** (made in Episode 5 or 6, used again in Episode 8), as two environment variables (below).

**This episode uses a GPU, and the server stays up while you test.** It is billed per second while a container runs, including the idle window after your last request (120 seconds). The first start builds a large image (vLLM brings PyTorch). Check Modal's pricing page and your usage page first. A deployed app keeps its URL until you stop it, but with no requests the container shuts down after the idle window.

| File | Try it |
|---|---|
| `code/serve_lora.py` | `modal serve serve_lora.py` starts the server at a temporary URL (Ctrl-C to stop) |
| `code/serve_lora.py` | `modal deploy serve_lora.py` deploys it (stays until you stop it) |
| `code/serve_merged.py` | Option: serve **only** the fine-tuned model. `modal run serve_merged.py` merges the adapter (CPU, once), then `modal serve serve_merged.py` |
| `code/client.py` | `python client.py "$SERVER_URL" "Why did the chicken cross the road?"` (needs `pip install requests`) |
| `code/cleanup_ep13.py` | `python cleanup_ep13.py` (run last) |

Settings without editing the file: `EP13_GPU=L40S`, `EP13_MAX_LEN=4096`.

## What changed since Episode 8

Two things, both in `serve_lora.py`:

1. **The adapter.** vLLM gets `--enable-lora --lora-modules chicken-lora=/outputs/chicken-lora`. The same server now answers as two models: `qwen2.5-1.5b-instruct` (the base model) and `chicken-lora` (base + adapter). The client picks one with the `model` field of the request. Both are on so that you can compare them while testing. With this server the base model stays available to anyone with a token, even if your app only calls `chicken-lora`.

**Only the fine-tuned model.** `serve_merged.py` adds the adapter into the base weights once (`modal run serve_merged.py`, on a CPU, about 3 GB saved in a new Volume `ep13-merged`) and serves that single model under the name `chicken-lora`. There is no base model on that server and no `--enable-lora`. Ask it with `python client.py "$SERVER_URL" "..."` (the default model name is `chicken-lora`).
2. **The proxy token (optional test).** The proxy token check is the same as in Episode 8: Modal checks it before a request reaches the server. This episode tests it on purpose: a good request, a request with no token and a request with a wrong token.

## Test it

Set the token in the terminal where you call the server (the secret is shown only once when you create a token: never put it in a file, a chat or a screenshot):

```
export PROXY_KEY=wk-...
export PROXY_SECRET=ws-...
export SERVER_URL="https://<the URL that modal serve or modal deploy prints>"
```

1. A good request. It lists both models:
   ```
   curl "$SERVER_URL/v1/models" -H "Modal-Key: $PROXY_KEY" -H "Modal-Secret: $PROXY_SECRET"
   ```
2. A missing token. It must be rejected with `401`:
   ```
   curl -i "$SERVER_URL/v1/models"
   ```
3. A wrong token. It must be rejected with `401`:
   ```
   curl -i "$SERVER_URL/v1/models" -H "Modal-Key: wk-wrong" -H "Modal-Secret: ws-wrong"
   ```
4. Ask each model the same question:
   ```
   python client.py "$SERVER_URL" "Why did the chicken cross the road?" --no-stream
   python client.py "$SERVER_URL" "Why did the chicken cross the road?" --model qwen2.5-1.5b-instruct --no-stream
   ```

A cold server answers `503` while it starts. `client.py` waits for it. The server URL contains your workspace name: do not post it.

## Exercise

Ask `chicken-lora` a question from Episode 9's `data/test.jsonl`, and compare the answer with the reference. Then ask `chicken-lora` the same question three times with `--temperature 0` and three times with `--temperature 0.7`. What do you see?

## Cleanup, the last step

Press Ctrl-C in the serve terminal, or run `python cleanup_ep13.py` (it stops the apps `ep13-serve-lora` and `ep13-serve-merged`, and deletes the Volume `ep13-merged` if you created it with `serve_merged.py`; Modal asks you to confirm). The two Volumes from Episode 11 are not touched: they are deleted by Episode 11's cleanup script. Do not run `modal volume list` and paste it in a shared workspace: it shows everyone's Volumes.

## Model

`Qwen/Qwen2.5-1.5B-Instruct` (revision pinned in Episode 11), Apache 2.0 license on its Hugging Face model card, not gated. vLLM is pinned to 0.35.0. The adapter is the one you trained in Episode 11 (rank 8). Check the license for any model you use yourself.

Never commit your Modal token, a proxy token secret, a `.env` file, or screenshots of `modal token info`.
