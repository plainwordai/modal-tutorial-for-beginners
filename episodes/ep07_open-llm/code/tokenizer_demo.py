"""Episode 7: what a tokenizer does. Text goes in, token ids come out, and back.

Run it from this folder, with your virtual environment active:

  modal run tokenizer_demo.py
  modal run tokenizer_demo.py --text "Your own sentence here."

It runs on a CPU in the cloud (no GPU needed) and downloads only the small
tokenizer files, not the model. It prints, for each text, the number of
words, the number of tokens, the tokens themselves, and the text decoded back.
"""
import modal

MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"
REVISION = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"

image = modal.Image.debian_slim().pip_install(
    "transformers==5.20.2",
    "huggingface_hub==2.8.0",
)

app = modal.App("ep07-tokenizer", image=image)

SAMPLES = [
    "Hello, world!",
    "The quick brown fox jumps over the lazy dog.",
    "Supercalifragilisticexpialidocious",
    "def add(a, b): return a + b",
    "你好，世界",
]


@app.function()
def tokenize(texts: list[str]) -> list[dict]:
    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(MODEL_ID, revision=REVISION)
    rows = []
    for text in texts:
        ids = tok.encode(text)
        rows.append(
            {
                "text": text,
                "words": len(text.split()),
                "ids": ids,
                "pieces": [tok.decode([i]) for i in ids],  # each token as text
                "decoded": tok.decode(ids),
            }
        )
    return rows


@app.local_entrypoint()
def main(text: str = ""):
    texts = [text] if text else SAMPLES
    for row in tokenize.remote(texts):
        print(f"\ntext:     {row['text']}")
        print(f"words:    {row['words']}   tokens: {len(row['ids'])}")
        print(f"ids:      {row['ids']}")
        print(f"pieces:   {row['pieces']}   (a leading space belongs to the token)")
        print(f"decoded:  {row['decoded']}")
