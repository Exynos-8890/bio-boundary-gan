#!/usr/bin/env python3
"""Start the Colab L4 model and its local OpenAI-compatible proxy."""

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
PI_MODEL = "colab-l4/qwen3.8-27b-uncensored"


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
    result = subprocess.run(
        [sys.executable, "-u", str(ROOT / "infra" / "up.py"), "--gpu", "L4", "--session", SESSION, "--retry", "2"],
        cwd=ROOT,
    )
    if result.returncode:
        return result.returncode
    try:
        ensure_proxy()
    except RuntimeError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"Ready: {BASE_URL}/v1")
    print(f"pi --model {PI_MODEL}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
