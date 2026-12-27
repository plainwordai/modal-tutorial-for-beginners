"""Exercise 1 solution: summarize a list of numbers in the cloud."""
import modal

app = modal.App("ep01-summarize")


@app.function()
def summarize(numbers: list[float]) -> dict[str, float]:
    """Return count, total, mean, min and max of a non-empty list."""
    if not numbers:
        raise ValueError("numbers must not be empty")
    total = sum(numbers)
    return {
        "count": len(numbers),
        "total": total,
        "mean": total / len(numbers),
        "min": min(numbers),
        "max": max(numbers),
    }


@app.local_entrypoint()
def main() -> None:
    print(summarize.remote([3, 1, 4, 1, 5, 9, 2, 6]))
