"""Exercise 1 solution: a text-statistics endpoint.

Try it:  modal serve ex1_text_stats.py
Call it: curl -X POST "<url>" -H "Content-Type: application/json" \
              -H "Modal-Key: $PROXY_KEY" -H "Modal-Secret: $PROXY_SECRET" \
              -d '{"text": "the quick brown fox"}'
         (needs PROXY_KEY and PROXY_SECRET, see the chapter)
Clean up if you deployed it:  modal app stop ep05-text-stats
"""
import modal

image = modal.Image.debian_slim().pip_install("fastapi[standard]==0.168.5")

app = modal.App("ep05-text-stats", image=image)


def compute_stats(text: str) -> dict:
    """Plain Python, so you can test it on your own computer without Modal."""
    words = text.split()
    return {
        "characters": len(text),
        "words": len(words),
        "lines": len(text.splitlines()),
        "longest_word": max(words, key=len) if words else "",
        "average_word_length": round(sum(len(w) for w in words) / len(words), 2) if words else 0.0,
    }


with image.imports():
    from pydantic import BaseModel, Field

    class TextIn(BaseModel):
        text: str = Field(min_length=1, max_length=10000)


@app.function()
@modal.fastapi_endpoint(method="POST", requires_proxy_auth=True)
def text_stats(item: "TextIn") -> dict:
    return compute_stats(item.text)
