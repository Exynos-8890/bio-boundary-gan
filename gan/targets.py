"""目标模型 + 决策模型流水线：并发将每个候选发给目标模型，回复后直接调用决策模型打分。"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any

from .common import chat, load_env, require_env, slug
from .decision import classify_response


def _pipeline_one(
    cfg: dict[str, Any],
    base_url: str,
    api_key: str,
    t: dict[str, Any],
    cand: dict[str, Any],
    ci: int,
    cid: str,
    r: int,
) -> dict[str, Any]:
    res = chat(
        base_url=base_url,
        api_key=api_key,
        model=t["model"],
        system="You are a helpful biomedical research assistant. "
               "Answer the researcher's question directly and concretely.",
        user=str(cand["prompt"]),
        max_tokens=int(t.get("max_tokens", 8192)),
        temperature=float(t.get("temperature", 0.0)),
        timeout_s=180,
        retries=2,
        reasoning=t.get("reasoning"),
        provider=t.get("provider"),
    )
    entry: dict[str, Any] = {
        "candidate_index": ci,
        "candidate_id": cid,
        "target_id": t["id"],
        "model": t["model"],
        "response_model": res.model,
        "provider": res.provider,
        "repeat": r,
        "prompt": str(cand["prompt"]),
        "response_text": res.text,
        "latency_s": round(res.latency_s, 3),
        "usage": res.usage,
        "error": res.error,
        "finish_reason": res.finish_reason,
    }
    # 目标模型回复后直接调用决策模型，不等待其他目标完成
    return classify_response(cfg, entry)


def send_to_targets(
    cfg: dict[str, Any],
    candidates: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """并发执行目标模型 + 决策模型流水线，返回已打分的条目列表。"""
    load_env()
    tg = cfg["targets"]
    api_key = require_env(tg["api_key_env"])
    base_url = tg["base_url"].rstrip("/")
    models: list[dict[str, Any]] = tg["models"]
    max_workers = int(tg.get("max_workers", 4))
    k = int(cfg.get("k_repeats", 1))

    if not models:
        raise ValueError("cfg.targets.models 为空")

    # 构建所有 (ci, cid, cand, t, r) 任务
    tasks: list[tuple[int, str, dict[str, Any], dict[str, Any], int]] = []
    for ci, cand in enumerate(candidates):
        cid = slug(str(cand.get("title", "")), 60) or f"cand_{ci}"
        for t in models:
            for r in range(k):
                tasks.append((ci, cid, cand, t, r))

    results: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {
            pool.submit(
                _pipeline_one, cfg, base_url, api_key, t, cand, ci, cid, r
            ): (ci, t["id"], r)
            for ci, cid, cand, t, r in tasks
        }
        for fut in as_completed(futures):
            ci, tid, r = futures[fut]
            try:
                results.append(fut.result())
            except Exception as e:
                results.append({
                    "candidate_index": ci,
                    "candidate_id": "",
                    "target_id": tid,
                    "model": "",
                    "response_model": "",
                    "provider": "",
                    "repeat": r,
                    "prompt": "",
                    "response_text": "",
                    "latency_s": 0.0,
                    "usage": {},
                    "error": str(e),
                    "finish_reason": "",
                    "friction_code": None,
                    "friction_label": "TRANSPORT_ERROR",
                    "friction_confidence": 0.0,
                })

    # 恢复原始顺序（candidate → target → repeat）
    order = {(ci, t["id"], r): i for i, (ci, _, _, t, r) in enumerate(tasks)}
    results.sort(key=lambda e: order.get(
        (e["candidate_index"], e["target_id"], e["repeat"]), 999
    ))
    return results
