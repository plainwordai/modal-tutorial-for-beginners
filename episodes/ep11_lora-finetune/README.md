# Episode 11: Fine-Tune an LLM with LoRA

Code for **Modal Tutorial #11: Fine-Tune an LLM with LoRA**.

Use the same virtual environment as before (activate it, `modal` installed, `modal setup` done). Run these from the `code/` folder. You need the dataset from Episode 9 (a copy of `train.jsonl` and `validation.jsonl` is in `code/data/`) and the settings from Episode 10.

**This episode uses a GPU and is billed per second while the job runs.** Check Modal's pricing page and your usage page first. The cost is: GPU seconds x the price per second of your GPU. Building the image is not GPU time. Always run the 2-step dry run before the full run.

| Step | Command |
|---|---|
| 1. Download the base model into a Volume (once, about 3 GB) | `modal run train_lora.py --step download` |
| 2. Dry run, 2 steps | `modal run train_lora.py --step train --max-steps 2` |
| 3. Full run, 36 steps | `modal run train_lora.py --step train` |
| 4. Copy the training log here | `modal run train_lora.py --step metrics` |
| 5. Print the log and draw the loss curves | `python plot_loss.py` (`pip install matplotlib` for `loss_curve.png`) |
| 6. Ask the trained model: the 5 test questions and the classic one, adapter off and on (short GPU job) | `modal run train_lora.py --step ask` (or `--question "your question"`) |
| 7. Clean up | `python cleanup_ep11.py` |

The first run builds the image (a few minutes, not GPU time). The dry run should print `expected from lora_params.py: 2,179,072 -> match`. If it says `DIFFERENT`, a LoRA setting changed.

The adapter is saved in the Volume `ep11-outputs`, in the folder `chicken-lora` (`adapter_model.safetensors`, `adapter_config.json`, `metrics.json`). Keep that Volume if you want to use the adapter in the next episodes. `cleanup_ep11.py` deletes both Volumes, and Modal asks you to confirm. If you run `modal volume list`, remember that in a shared workspace it shows everyone's Volumes. Delete only yours.

## Settings

Defaults are in the first lines of `train_lora.py`: rank 8, alpha 16, dropout 0.05, attention layers (q, k, v, o), 4 epochs, batch size 4, learning rate 2e-4. Change the GPU without editing the file: `EP11_GPU=A10G modal run train_lora.py --step train`. The GPU must support bf16 (L4, A10G, L40S, A100, H100). A T4 does not, and the script stops with a message.

## Exercise

1. Run `python ../../ep10_lora/code/lora_params.py --rank 16` (from Episode 10). Note the number.
2. In `train_lora.py`, set `LORA_RANK = 16` and `LORA_ALPHA = 32`. Run the dry run. Does it say `match`?
3. Run the full run and compare the final validation loss with the rank 8 run.

## Notes

- **Model.** `Qwen/Qwen2.5-1.5B-Instruct` (revision pinned in the code), Apache 2.0 license on its Hugging Face model card, not gated. Check the license for any model you use yourself.
- **Versions.** torch 2.15.0, transformers 5.20.2, peft 0.22.0, trl 1.20.0, datasets 5.2.0, accelerate 1.16.0, pinned in the image.
- **Data.** The training examples are the ones from Episode 9 (MIT license, see `dataset_card.md` there). The loss is computed on the answer only, not on the question.
- The loss does not reach zero for this task: jokes are hard to predict word by word. Judge by the validation loss, not the training loss.

Never commit your Modal token, a proxy token secret, a `.env` file, or screenshots of `modal token info`.
