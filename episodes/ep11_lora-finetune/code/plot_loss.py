"""Print the training log and, if matplotlib is installed, save loss_curve.png.

Run it after:  modal run train_lora.py --step metrics
  python plot_loss.py
Optional picture:  pip install matplotlib
"""
import json

with open("metrics.json") as f:
    m = json.load(f)

log = m["log_history"]
train = [(h["step"], h["loss"]) for h in log if "loss" in h]
val = sorted({h["step"]: h["eval_loss"] for h in log if "eval_loss" in h}.items())  # one row per step

print(f"steps: {m['steps']}   train time: {m['train_seconds']} s   peak GPU memory: {m['peak_gpu_memory_gib']} GiB")
print()
print("step   validation loss")
for step, loss in val:
    print(f"{step:>4}   {loss:.3f}")
print()
print(f"training loss: first 5 steps average {sum(l for _, l in train[:5]) / 5:.3f}, last 5 steps average {sum(l for _, l in train[-5:]) / 5:.3f}")
print()
print(f"Q: {m['question']}")
print(f"  adapter off: {m['answer_adapter_off']}")
print(f"  adapter on:  {m['answer_adapter_on']}")

try:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    print("\n(install matplotlib to also get loss_curve.png)")
else:
    plt.figure(figsize=(7, 4))
    plt.plot(*zip(*train), label="training loss (every step)", alpha=0.5)
    plt.plot(*zip(*val), label="validation loss", marker="o")
    plt.xlabel("step")
    plt.ylabel("loss")
    plt.legend()
    plt.tight_layout()
    plt.savefig("loss_curve.png", dpi=150)
    print("\nsaved loss_curve.png")
