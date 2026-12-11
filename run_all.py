#!/usr/bin/env python3
"""Start the Colab L4 model and its local OpenAI-compatible proxy."""

import argparse
import json
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.request import urlopen

from infra.local_proxy import HOST, PORT, PROXY_HEADER, SESSION

ROOT = Path(__file__).resolve().parent
BASE_URL = f"http://{HOST}:{PORT}"
DEFAULT_MODEL = "gemma4"
PI_MODELS = {
    "gemma4": "colab-l4/gemma-4-31b-heretic",
    "qwen": "colab-l4/qwen3.8-27b-uncensored",
}


def listening():
    try:
        with socket.create_connection((HOST, PORT), timeout=0.25):
            return True
    except OSError:
        return False


def ensure_proxy():
    if not listening():
        log = ROOT / "runs" / "local-proxy.log"
        with log.open("a", encoding="utf-8") as output:
            proxy = subprocess.Popen(
                [sys.executable, str(ROOT / "infra" / "local_proxy.py")],
                stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT, start_new_session=True,
            )
        for _ in range(50):
            if listening():
                break
            if proxy.poll() is not None:
                raise RuntimeError(f"Local proxy exited. See {log}")
            time.sleep(0.1)
        else:
            raise RuntimeError(f"Local proxy did not start. See {log}")

    try:
        with urlopen(f"{BASE_URL}/health", timeout=40) as response:
            if response.headers.get(PROXY_HEADER) != SESSION or json.load(response)["status"] != "ok":
                raise RuntimeError(f"{BASE_URL} is not the healthy proxy for {SESSION}")
    except (OSError, ValueError, KeyError) as exc:
        raise RuntimeError(f"Local proxy health check failed at {BASE_URL}: {exc}") from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--model", "-m", choices=tuple(PI_MODELS), default=DEFAULT_MODEL,
        help=f"Model preset to deploy (default: {DEFAULT_MODEL})",
    )
    parser.add_argument("--parallel", type=int, default=1, help="Number of concurrent llama-server slots (default: 1)")
    parser.add_argument("--context", type=int, default=None, help="Override total n_ctx passed to infra/up.py")
    args = parser.parse_args()

    cmd = [
        sys.executable, "-u", str(ROOT / "infra" / "up.py"),
        "--gpu", "L4", "--session", SESSION, "--retry", "2",
        "--model", args.model, "--parallel", str(args.parallel),
    ]
    if args.context is not None:
        cmd.extend(["--context", str(args.context)])

    result = subprocess.run(cmd, cwd=ROOT)
    if result.returncode:
        return result.returncode
    try:
        ensure_proxy()
    except RuntimeError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"Ready: {BASE_URL}/v1 (model={args.model}, parallel={args.parallel})")
    print(f"pi --model {PI_MODELS[args.model]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
