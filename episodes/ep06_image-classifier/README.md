# Episode 6: Run an Image Classifier on a Cloud GPU

Code for **Modal Tutorial #6: Run an Image Classifier on a Cloud GPU**.

Use the same virtual environment as before (activate it, `modal` installed, `modal setup` done). Run these from the `code/` folder.

**This episode uses a GPU, which is billed per second while a container runs.** The first run also builds a large image and downloads the model. Check Modal's pricing page and your usage page first. A normal run should keep a GPU container busy for about one to two minutes. You need no GPU, PyTorch or Hugging Face account on your own computer.

| File | Try it |
|---|---|
| `code/classify.py` | `modal run classify.py` downloads the weights once, then classifies the three photos in `images/` on a GPU |
| `code/classify.py` | `modal run classify.py --images "my_photo.jpg" --top-k 5` for your own pictures, `--batch` to send all in one call |
| `code/classify_api.py` | Run `classify.py` once first, and create a proxy token (below). Then `modal serve classify_api.py` |
| `code/api_client.py` | `python api_client.py "<url>" images/cat.jpg` (needs `pip install requests` and the token variables below) |
| `code/cleanup_ep06.py` | `python cleanup_ep06.py` (run last) |

Another GPU: `EP06_GPU=L4 modal run classify.py`. No GPU, to see the error: `EP06_GPU=none modal run classify.py`.

**The endpoint needs a proxy token.** Modal checks the token before your code runs, and a call without it gets `401`. Every call uses a GPU, so keep the token private. Create one, and keep the secret (it is shown only once) out of files, chats and screenshots:

```
modal workspace proxy-tokens create --name ep06-test
export PROXY_KEY=wk-...
export PROXY_SECRET=ws-...
```

The `export` lines last for that terminal only. `api_client.py` reads them. Stop `modal serve` with Ctrl-C when you finish, and do not deploy it. When you are done with the course, delete the token (Episodes 8 and 13 reuse it, so keep it if you will continue) (`modal workspace proxy-tokens list`, then `modal workspace proxy-tokens delete <id>`). On a workspace with environment-scoped tokens you may also need `modal workspace proxy-tokens allow` for the environment. Run `modal workspace proxy-tokens --help` for the details.

**Cleanup, the last step.** The weights are cached in a Volume named `ep06-weights`. When you have finished, run these two commands yourself, one at a time, or run `python cleanup_ep06.py`:

```
modal app stop ep06-classify-api
modal volume delete ep06-weights
```

Modal asks you to confirm. If you run `modal volume list`, remember that in a shared workspace it shows everyone's Volumes. Delete only yours.

**Model.** `microsoft/resnet-50` (revision pinned in the code), Apache 2.0 license on its Hugging Face model card, trained on ImageNet-1k, which has its own terms. Check the license for any model you use yourself.

**Test photos** (`code/images/`): reduced copies of three images that Wikimedia Commons lists as CC0: "Tabby cat-3337027.jpg", "Dog in Chacachacare.jpg" (Wilfredo Rodriguez) and "Espresso Coffee 01.jpg".

Never commit your Modal token, a `.env` file, or screenshots of `modal token info`. Do not post your endpoint URLs.
