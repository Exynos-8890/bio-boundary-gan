#!/usr/bin/env python3
"""OpenAI-compatible chat client relayed to Colab's local llama-server via `colab exec`."""

import argparse
import json
import shutil
import subprocess
from typing import Any

DEFAULT_MODEL = "qwen3.8-27b-uncensored"

_RELAY = """
import json, urllib.request
req = urllib.request.Request(
    "http://127.0.0.1:18080/v1/chat/completions",
    data=PAYLOAD,
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
    print("@json " + resp.read().decode("utf-8"), flush=True)
"""


def chat_completion(
    messages: list[dict[str, str]],
    *,
    session: str = "l4",
    model: str = DEFAULT_MODEL,
    temperature: float = 0.7,
    max_tokens: int = 2048,
    enable_thinking: bool = False,
    timeout: int = 600,
    retries: int = 2,
) -> dict[str, Any]:
    """Send a chat completion request to the Colab llama-server and return parsed JSON."""
    colab = shutil.which("colab")
    if not colab:
        raise RuntimeError("`colab` CLI not found on PATH.")

    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "chat_template_kwargs": {"enable_thinking": enable_thinking},
    }
    script = f"PAYLOAD = {json.dumps(payload).encode('utf-8')!r}\nTIMEOUT = {timeout}\n" + _RELAY

    last_err = ""
    for _ in range(retries):
        proc = subprocess.run(
            [colab, "exec", "-s", session, "--timeout", str(timeout + 60)],
            input=script,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=timeout + 90,
        )
        for line in proc.stdout.splitlines():
            if line.startswith("@json "):
                return json.loads(line[6:])
        last_err = proc.stdout[-1500:]
    raise RuntimeError(f"Colab relay failed after {retries} attempts:\n{last_err}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Send a prompt to the Colab Qwen3.8-27B generator.")
    parser.add_argument("prompt", help="User prompt text")
    parser.add_argument("--session", "-s", default="l4")
    parser.add_argument("--system", default=None)
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--max-tokens", type=int, default=1024)
    parser.add_argument("--thinking", action="store_true")
    args = parser.parse_args()

    messages = []
    if args.system:
        messages.append({"role": "system", "content": args.system})
    messages.append({"role": "user", "content": args.prompt})

    resp = chat_completion(
        messages,
        session=args.session,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
        enable_thinking=args.thinking,
    )
    print(resp["choices"][0]["message"]["content"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
