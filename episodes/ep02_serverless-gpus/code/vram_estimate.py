"""Episode 2: a rough estimate of the GPU memory (VRAM) a model's weights need.

Runs on your own computer, no Modal and no cost:

  python vram_estimate.py 7          # a 7 billion parameter model
  python vram_estimate.py 70 --bits 4
  python vram_estimate.py 7 --bits 16 --overhead 0.2

This is a rule of thumb, not a measurement. Real usage also depends on the
context length, batch size and the software you use.
"""
import argparse

GB = 1024**3


def weights_gb(params_billion: float, bits: int) -> float:
    """Memory for the weights alone, in GB (1 GB = 2**30 bytes)."""
    return params_billion * 1e9 * (bits / 8) / GB


def estimate_gb(params_billion: float, bits: int = 16, overhead: float = 0.2) -> float:
    """Weights plus a fraction for activations and the KV cache."""
    return weights_gb(params_billion, bits) * (1 + overhead)


def main() -> None:
    parser = argparse.ArgumentParser(description="Rough VRAM estimate for a model.")
    parser.add_argument("params_billion", type=float, help="model size in billions of parameters")
    parser.add_argument("--bits", type=int, default=16, choices=[4, 8, 16, 32], help="bits per weight (default 16)")
    parser.add_argument("--overhead", type=float, default=0.2, help="extra fraction on top of the weights (default 0.2)")
    args = parser.parse_args()

    w = weights_gb(args.params_billion, args.bits)
    total = estimate_gb(args.params_billion, args.bits, args.overhead)
    print(f"{args.params_billion:g}B parameters at {args.bits}-bit")
    print(f"  weights alone : {w:.1f} GB")
    print(f"  rough total   : {total:.1f} GB (with {args.overhead:.0%} overhead)")


if __name__ == "__main__":
    main()
