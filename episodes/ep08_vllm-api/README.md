# Episode 8: Deploy an LLM Inference API with vLLM

Code for **Modal Tutorial #8: Deploy an LLM Inference API with vLLM**.

Use the same virtual environment as before (activate it, `modal` installed, `modal setup` done). Run these from the `code/` folder. You also need the **proxy token** from Episode 6, as two environment variables (below).

**This episode uses a GPU, and the server stays up while you test.** It is billed per second while a container runs, including the idle window after your last request (120 seconds). The first start builds a large image (vLLM brings PyTorch) and the weights are about 3 GB. Check Modal's pricing page and your usage page first. Press Ctrl-C when you finish testing.

| File | Try it |
|---|---|
| `code/vllm_server.py` | `modal run vllm_server.py` downloads the weights into a Volume (once) |
| `code/vllm_server.py` | `modal serve vllm_server.py` starts the server at a temporary URL (Ctrl-C to stop) |
| `code/client.py` | `python client.py "$SERVER_URL" "Why did the chicken cross the road?"` (needs `pip install requests`) |
| `code/cleanup_ep08.py` | `python cleanup_ep08.py` (run last) |

Settings without editing the file: `EP08_GPU=L40S`, `EP08_MAX_LEN=2048`, `EP08_FAST_BOOT=0`.

**The server needs a proxy token.** A call without one gets `401`. Set the token in the terminal where you call the server (the secret is shown only once when you create a token: never put it in a file, a chat or a screenshot):

```
export PROXY_KEY=wk-...
export PROXY_SECRET=ws-...
export SERVER_URL="https://<the URL that modal serve prints>"
curl -i "$SERVER_URL/v1/models" -H "Modal-Key: $PROXY_KEY" -H "Modal-Secret: $PROXY_SECRET"
```

A cold server answers `503` while it starts (about two minutes in our run, after the image was built). `client.py` waits for it. The server URL contains your workspace name: do not post it.

**Cleanup, the last step.** Press Ctrl-C in the serve terminal. Then run `modal volume delete ep08-weights`, or `python cleanup_ep08.py`, which also stops the app. Modal asks you to confirm. If you run `modal volume list`, remember that in a shared workspace it shows everyone's Volumes. Delete only yours.

**Model.** `Qwen/Qwen2.5-1.5B-Instruct` (revision pinned in the code), Apache 2.0 license on its Hugging Face model card, not gated. vLLM is pinned to 0.35.0. Check the license for any model you use yourself.

Never commit your Modal token, a proxy token secret, a `.env` file, or screenshots of `modal token info`.
