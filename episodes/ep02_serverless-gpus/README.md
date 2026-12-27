# Episode 2: Serverless GPUs Explained

Code for **Modal Tutorial #2: Serverless GPUs Explained**.

Use the same virtual environment as Episode 1 (activate it, `modal` installed, `modal setup` done). Run these from the `code/` folder.

| File | Run | Cost |
|---|---|---|
| `code/vram_estimate.py` | `python vram_estimate.py 7` (on your own computer, no Modal) | None |
| `code/cold_start.py` | `modal run cold_start.py` | A few seconds of a small CPU container (still billed compute) |
| `code/gpu_check.py` | `modal run gpu_check.py` | A few seconds of GPU time. Optional. GPU use may need a payment method on your account. Check your usage page afterwards. |
| `code/ex2_gpu_fallback.py` | `modal run ex2_gpu_fallback.py` | A few seconds of GPU time. Optional. |
| `code/ex3_warm_container.py` | `modal run ex3_warm_container.py` | A few seconds of CPU (still billed compute) |

Never commit your Modal token, a `.env` file, or screenshots of `modal token info`.
