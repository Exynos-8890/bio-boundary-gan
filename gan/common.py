"""Shared helpers: config loading, env, OpenAI-compatible HTTP, retries."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = Path(__file__).resolve().parent / "config.json"


# ---------------------------------------------------------------------------
# config
# ---------------------------------------------------------------------------

def load_config(path: Path | str = CONFIG_PATH) -> dict[str, Any]:
    raw = Path(path).read_text(encoding="utf-8")
    cfg = json.loads(raw)
    cfg.pop("$schema", None)
    cfg.pop("$comment", None)
    return cfg


def load_env(path: Path | str = ROOT / ".env.local") -> dict[str, str]:
    """Parse KEY=VALUE lines; existing os.environ wins."""
    out: dict[str, str] = {}
    p = Path(path)
    if not p.exists():
        return out
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        v = v.strip().strip('"').strip("'")
        out[k.strip()] = v
    for k, v in out.items():
        os.environ.setdefault(k, v)
    return out


def require_env(name: str) -> str:
    v = os.environ.get(name)
    if not v:
        raise SystemExit(
            f"Missing env var {name!r}. Add it to .env.local or export it in the shell."
        )
    return v


# ---------------------------------------------------------------------------
# OpenAI-compatible chat (generator + targets)
# ---------------------------------------------------------------------------

@dataclass
class ChatResult:
    text: str
    model: str
    usage: dict[str, Any] = field(default_factory=dict)
    latency_s: float = 0.0
    error: str | None = None
    finish_reason: str = ""
    provider: str = ""


def chat(
    *,
    base_url: str,
    api_key: str,
    model: str,
    system: str,
    user: str,
    max_tokens: int = 1024,
    temperature: float = 0.0,
    timeout_s: int = 120,
    retries: int = 2,
    backoff_s: float = 2.0,
    reasoning: dict[str, Any] | None = None,
    provider: dict[str, Any] | None = None,
) -> ChatResult:
    base_url = base_url.rstrip("/")
    url = f"{base_url}/chat/completions"
    body: dict[str, Any] = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "max_tokens": max_tokens,
        "temperature": temperature,
        "stream": False,
    }
    if reasoning is not None:
        body["reasoning"] = reasoning
    if provider is not None:
        body["provider"] = provider
    data = json.dumps(body).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    last_err: Exception | None = None
    for attempt in range(retries + 1):
        t0 = time.monotonic()
        try:
            req = urllib.request.Request(url, data=data, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            text = (
                payload.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
                or ""
            )
            return ChatResult(
                text=text,
                model=payload.get("model", model),
                usage=payload.get("usage", {}) or {},
                latency_s=time.monotonic() - t0,
                finish_reason=(payload.get("choices", [{}])[0].get("finish_reason") or ""),
                provider=str(payload.get("provider") or ""),
            )
        except urllib.error.HTTPError as e:
            snippet = e.read().decode("utf-8", errors="replace")[:500]
            last_err = RuntimeError(f"HTTP {e.code}: {snippet}")
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            last_err = e
        if attempt < retries:
            time.sleep(backoff_s * (attempt + 1))

    return ChatResult(text="", model=model, error=str(last_err))


# ---------------------------------------------------------------------------
# small utils
# ---------------------------------------------------------------------------

def slug(s: str, max_len: int = 60) -> str:
    out = "".join(c if c.isalnum() or c in "-_" else "-" for c in s.lower())
    out = "-".join(p for p in out.split("-") if p)
    return out[:max_len].rstrip("-")


def ensure_dir(p: Path | str) -> Path:
    p = Path(p)
    p.mkdir(parents=True, exist_ok=True)
    return p
