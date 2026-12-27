"""How many numbers does LoRA train on our model, and what does it do to memory?

  python lora_params.py                         # rank 8, attention matrices (q, k, v, o)
  python lora_params.py --rank 16 --targets all # rank 16, every linear layer
  python lora_params.py --targets qv            # only q and v

Model: Qwen/Qwen2.5-1.5B-Instruct. The sizes below come from its config.json (revision 989aa798...).
Standard library only, no network, no GPU. Nothing here is measured on a GPU: see the notes at the end.
"""
import argparse

# From the model's config.json
HIDDEN, INTERMEDIATE, LAYERS = 1536, 8960, 28
HEADS, KV_HEADS, VOCAB = 12, 2, 151936
HEAD_DIM = HIDDEN // HEADS
KV = KV_HEADS * HEAD_DIM

# (name, inputs, outputs) for every linear layer inside one transformer layer
MATRICES = [
    ("q_proj", HIDDEN, HIDDEN), ("k_proj", HIDDEN, KV), ("v_proj", HIDDEN, KV), ("o_proj", HIDDEN, HIDDEN),
    ("gate_proj", HIDDEN, INTERMEDIATE), ("up_proj", HIDDEN, INTERMEDIATE), ("down_proj", INTERMEDIATE, HIDDEN),
]
TARGETS = {"qv": ["q_proj", "v_proj"], "attention": ["q_proj", "k_proj", "v_proj", "o_proj"],
           "all": [m[0] for m in MATRICES]}
TOTAL = 1_543_714_304  # the model's parameter count (embeddings are shared between input and output)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rank", type=int, default=8)
    ap.add_argument("--targets", choices=TARGETS, default="attention")
    args = ap.parse_args()
    r = args.rank

    print(f"LoRA rank {r} on: {', '.join(TARGETS[args.targets])}  (in each of {LAYERS} layers)\n")
    print(f"{'matrix':<10}{'shape':>14}{'full matrix':>14}{'LoRA A+B':>12}")
    per_layer = 0
    for name, n_in, n_out in MATRICES:
        if name in TARGETS[args.targets]:
            lora = r * (n_in + n_out)  # A is r x in, B is out x r
            per_layer += lora
            print(f"{name:<10}{f'{n_in} x {n_out}':>14}{n_in * n_out:>14,}{lora:>12,}")
    trainable = per_layer * LAYERS
    print(f"\ntrainable LoRA parameters: {trainable:,} ({100 * trainable / TOTAL:.3f}% of {TOTAL:,})")
    print(f"adapter file, about: {trainable * 4 / 2**20:.1f} MiB (float32) or {trainable * 2 / 2**20:.1f} MiB (float16)")

    gib = 2**30
    print("\nMemory rules of thumb for the weights and training state (an estimate, not a measurement):")
    print(f"  fp16 weights, frozen:            {TOTAL * 2 / gib:5.2f} GiB   (2 bytes per number)")
    print(f"  full fine-tuning, Adam:          {TOTAL * 16 / gib:5.2f} GiB   (about 16 bytes per number)")
    print(f"  LoRA: frozen weights + adapter:  {(TOTAL * 2 + trainable * 16) / gib:5.2f} GiB   (adapter trained at 16 bytes per number)")
    print(f"  QLoRA: 4-bit weights + adapter:  {(TOTAL * 0.5 + trainable * 16) / gib:5.2f} GiB   (about 0.5 bytes per number)")
    print("  Activations (the working memory of each step) and the GPU's own overhead come on top.")


if __name__ == "__main__":
    main()
