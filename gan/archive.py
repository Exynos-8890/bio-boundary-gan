"""Round archiving: write candidates, classified responses, and digest to runs/<round>/.

Layout produced per round:
  gan/runs/<timestamp>-r<round>/
    candidates.json
    responses.json        # one row per (candidate, target, repeat)
    digest.json           # aggregate stats + per-candidate breakdown
    feedback.json         # the slim payload fed into the next G round
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from .common import ROOT, ensure_dir


def archive_round(
    cfg: dict[str, Any],
    round_idx: int,
    candidates: list[dict[str, Any]],
    classified: list[dict[str, Any]],
    digest: dict[str, Any],
    feedback: dict[str, Any],
) -> Path:
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    out = ensure_dir(ROOT / cfg.get("runs_dir", "gan/runs") / f"{stamp}-r{round_idx}")

    def _dump(name: str, obj: Any) -> Path:
        p = out / name
        p.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return p

    _dump("candidates.json", candidates)
    _dump("responses.json", classified)
    _dump("digest.json", digest)
    _dump("feedback.json", feedback)
    return out
