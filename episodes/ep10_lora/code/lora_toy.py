"""LoRA on a small scale, in plain Python: a 64 x 64 weight matrix and a rank-4 adapter.

  python lora_toy.py

W is the frozen weight: 64 x 64 = 4,096 numbers. The adapter is two thin matrices, B (64 x 4) and A (4 x 64):
512 numbers. The layer computes  W x + (alpha / rank) * B (A x)  for an input x.
At the start B is all zeros, so the adapter changes nothing. Training changes only B and A, never W.
At the end it shows how the saving grows with size, up to the real size of one matrix in our model.
"""
import random

SIZE, RANK, ALPHA = 64, 4, 8.0
SCALE = ALPHA / RANK
rng = random.Random(0)


def matvec(m, v):
    return [sum(row[j] * v[j] for j in range(len(v))) for row in m]


def layer(W, A, B, x):
    """W x + scale * B (A x): the frozen part plus the adapter."""
    base, adapter = matvec(W, x), matvec(B, matvec(A, x))
    return [b + SCALE * a for b, a in zip(base, adapter)]


W = [[rng.uniform(-1, 1) for _ in range(SIZE)] for _ in range(SIZE)]    # frozen
A = [[rng.uniform(-0.1, 0.1) for _ in range(SIZE)] for _ in range(RANK)]  # RANK x SIZE, starts small and random
B = [[0.0] * RANK for _ in range(SIZE)]                                  # SIZE x RANK, starts at zero
x = [rng.uniform(-1, 1) for _ in range(SIZE)]                            # an input
W_copy = [row[:] for row in W]


def show(label, v):
    print(f"  {label:<28}" + "  ".join(f"{n:7.3f}" for n in v[:4]) + "  ...")


print(f"W: {SIZE} x {SIZE} = {SIZE * SIZE:,} numbers (frozen)")
print(f"Adapter: B ({SIZE} x {RANK}) and A ({RANK} x {SIZE}) = {SIZE * RANK * 2:,} numbers. "
      f"rank {RANK}, alpha {ALPHA:g}, scale = alpha / rank = {SCALE:g}")

frozen = matvec(W, x)
print("\nStep 0: B is zero, so the adapter adds nothing.")
show("frozen model, first 4 outputs", frozen)
show("with adapter, first 4 outputs", layer(W, A, B, x))
print("  identical:", layer(W, A, B, x) == frozen)

B = [[rng.uniform(-0.5, 0.5) for _ in range(RANK)] for _ in range(SIZE)]  # pretend training moved B
trained = layer(W, A, B, x)
print("\nAfter 'training' (we just give B small values): only the adapter changed.")
show("with adapter, first 4 outputs", trained)
print(f"  largest change in any of the {SIZE} outputs: {max(abs(t - f) for t, f in zip(trained, frozen)):.3f}")
print("  W unchanged:", W == W_copy)
print(f"trainable numbers: {SIZE * RANK * 2:,} (A and B) instead of {SIZE * SIZE:,} (W): "
      f"{100 * SIZE * RANK * 2 / (SIZE * SIZE):.1f}%")

print("\nThe same idea at larger sizes (numbers in one matrix vs numbers in its adapter):")
for size, rank in [(64, 4), (1536, 8)]:
    full, adapter = size * size, rank * 2 * size   # A is rank x size, B is size x rank
    note = "  <- one matrix in our model" if size == 1536 else ""
    print(f"  {size:>4} x {size:<4} rank {rank}: {full:>9,} vs {adapter:>6,}  ({100 * adapter / full:.1f}%){note}")
