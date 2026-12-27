"""Call the Episode 13 server from your computer.

  export PROXY_KEY=wk-...      (see README.md)
  export PROXY_SECRET=ws-...
  python client.py "<server url>" "Why did the chicken cross the road?"
  python client.py "<server url>" "Tell me a story." --model qwen2.5-1.5b-instruct --no-stream

Needs:  pip install requests
"""
import argparse
import json
import os
import sys
import time

import requests

MODEL = "chicken-lora"  # or "qwen2.5-1.5b-instruct" for the base model


def headers():
    key, secret = os.environ.get("PROXY_KEY"), os.environ.get("PROXY_SECRET")
    if not key or not secret:
        print("PROXY_KEY and PROXY_SECRET are not set: the call will probably get a 401.")
        return {}
    return {"Modal-Key": key, "Modal-Secret": secret}


def wait_until_ready(base, hdrs, wait_seconds):
    """A cold server returns 503 (or no answer) while the container starts. Poll /health."""
    start = time.time()
    while time.time() - start < wait_seconds:
        try:
            r = requests.get(f"{base}/health", headers=hdrs, timeout=30)
            if r.status_code == 200:
                print(f"server ready after {time.time() - start:.1f}s")
                return
            if r.status_code in (401, 403):
                sys.exit(f"{r.status_code}: {r.text.strip()}")
            print(f"  not ready yet (status {r.status_code}), {time.time() - start:.0f}s")
        except requests.RequestException as e:
            print(f"  not ready yet ({type(e).__name__}), {time.time() - start:.0f}s")
        time.sleep(5)
    sys.exit("The server did not become ready in time.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("prompt")
    ap.add_argument("--model", default=MODEL, help="chicken-lora (fine-tuned) or qwen2.5-1.5b-instruct (base)")
    ap.add_argument("--max-tokens", type=int, default=150)
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--no-stream", action="store_true")
    ap.add_argument("--wait", type=int, default=600, help="seconds to wait for a cold start")
    a = ap.parse_args()

    base = a.url.rstrip("/")
    hdrs = headers()
    wait_until_ready(base, hdrs, a.wait)

    body = {
        "model": a.model,
        "messages": [{"role": "user", "content": a.prompt}],
        "max_tokens": a.max_tokens,
        "temperature": a.temperature,
        "stream": not a.no_stream,
    }
    if body["stream"]:
        body["stream_options"] = {"include_usage": True}

    start = time.time()
    r = requests.post(f"{base}/v1/chat/completions", headers=hdrs, json=body, stream=body["stream"], timeout=300)
    if r.status_code != 200:
        sys.exit(f"{r.status_code}: {r.text.strip()}")

    if not body["stream"]:
        data = r.json()
        total = time.time() - start
        print(data["choices"][0]["message"]["content"].strip())
        u = data["usage"]
        print(f"\n[{u['prompt_tokens']} prompt tokens, {u['completion_tokens']} new tokens, "
              f"{total:.2f}s in total, {u['completion_tokens'] / total:.0f} tokens/s]")
        return

    first = None
    usage = None
    for line in r.iter_lines(decode_unicode=True):
        if not line or not line.startswith("data: "):
            continue
        payload = line[len("data: "):]
        if payload == "[DONE]":
            break
        chunk = json.loads(payload)
        if chunk.get("usage"):
            usage = chunk["usage"]
        for choice in chunk.get("choices", []):
            piece = choice.get("delta", {}).get("content")
            if piece:
                if first is None:
                    first = time.time() - start
                print(piece, end="", flush=True)
    total = time.time() - start
    print()
    if usage and first is not None:
        gen = max(total - first, 1e-9)
        print(f"\n[{usage['prompt_tokens']} prompt tokens, {usage['completion_tokens']} new tokens, "
              f"first token after {first:.2f}s, total {total:.2f}s, "
              f"{usage['completion_tokens'] / gen:.0f} tokens/s after the first token]")


if __name__ == "__main__":
    main()
