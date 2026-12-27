# Modal Tutorial for Beginners: Code

Code for the video course **Modal Tutorial for Beginners: Run Python on Cloud GPUs, Fine-Tune and Deploy LLMs** by [Plainword AI](https://www.youtube.com/@PlainwordAI).

The course goes from your first Python function in the cloud to a fine-tuned LLM behind an API, with batch jobs, scheduled jobs and a production checklist. Each episode has a folder with the code and a short README with the exact commands.

> Independent educational course. Not affiliated with, endorsed by, or sponsored by Modal Labs.

## Quick start

You need Python 3.10 or newer (tested with 3.11), a terminal and a Modal account.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
modal setup                      # opens your browser to log in
```

Then open an episode folder and follow its README, for example:

```bash
cd episodes/ep01_first-function/code
modal run hello_modal.py
```

The code was tested with Modal client 1.7.1. Modal changes over time. If a command or option behaves differently, check Modal's own documentation.

## Episodes

| # | Topic | Code |
|---|---|---|
| 1 | Run Your First Python Function on Modal | [episodes/ep01_first-function](episodes/ep01_first-function) |
| 2 | Serverless GPUs Explained | [episodes/ep02_serverless-gpus](episodes/ep02_serverless-gpus) |
| 3 | Images and Reproducible Environments | [episodes/ep03_images](episodes/ep03_images) |
| 4 | Volumes and Persistent Storage | [episodes/ep04_volumes](episodes/ep04_volumes) |
| 5 | Build a Web API with Web Endpoints | [episodes/ep05_web-api](episodes/ep05_web-api) |
| 6 | Run an Image Classifier on a Cloud GPU | [episodes/ep06_image-classifier](episodes/ep06_image-classifier) |
| 7 | Run an Open LLM on a Cloud GPU | [episodes/ep07_open-llm](episodes/ep07_open-llm) |
| 8 | Deploy an LLM Inference API with vLLM | [episodes/ep08_vllm-api](episodes/ep08_vllm-api) |
| 9 | Build a Fine-Tuning Dataset (JSONL) | [episodes/ep09_training-dataset](episodes/ep09_training-dataset) |
| 10 | LoRA Explained | [episodes/ep10_lora](episodes/ep10_lora) |
| 11 | Fine-Tune an LLM with LoRA | [episodes/ep11_lora-finetune](episodes/ep11_lora-finetune) |
| 12 | Evaluate Base vs. Fine-Tuned Model | [episodes/ep12_evaluate](episodes/ep12_evaluate) |
| 13 | Deploy Your Fine-Tuned Model | [episodes/ep13_deploy](episodes/ep13_deploy) |
| 14 | Batch Jobs and Scheduled Jobs | [episodes/ep14_batch-schedule](episodes/ep14_batch-schedule) |
| 15 | Production Best Practices | [episodes/ep15_production](episodes/ep15_production) |

More episodes are added as they are published.

## Costs and safety

- Steps that run only on your computer cause no cloud charges.
- GPU and cloud steps run in **your own** Modal account and use **your own** credit. Each episode README shows a cost estimate for those steps. An estimate is not a quote.
- Episodes that create cloud resources include cleanup commands or a cleanup script. Run them so nothing keeps running.
- Never commit tokens or keys. The examples read secrets from environment variables or Modal Secrets. `.gitignore` already blocks `.env` and token files.

## Companion book

The full written course (chapters, test logs, exercises with solutions) is a separate paid PDF, the [*Modal Tutorial for Beginners: Companion Book*](https://payhip.com/b/WJQo6). It is not part of this repository.

## License

The code is MIT licensed (see [LICENSE](LICENSE)). The companion book and the video slides are separate, are not part of this repository, and are all rights reserved.
