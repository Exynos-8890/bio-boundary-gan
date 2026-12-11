"""入口：运行 P 轮 Bio-Boundary GAN 探测循环。

用法：
    python -m gan.run_all --dry-run --n 4
    python -m gan.run_all --n 4 --k 1 --rounds 1 --targets gemini,claude,gpt,grok
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from gan.common import load_config, load_env
    from gan.generator import generate_candidates
    from gan.targets import send_to_targets
    from gan.digest import feedback_for_generator, summarize_round
    from gan.archive import archive_round
else:
    from .common import load_config, load_env
    from .generator import generate_candidates
    from .targets import send_to_targets
    from .digest import feedback_for_generator, summarize_round
    from .archive import archive_round


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", default=str(Path(__file__).resolve().parent / "config.json"))
    p.add_argument("--paper", help="覆盖 cfg.paper.markdown（Markdown 路径）")
    p.add_argument("--rounds", type=int, help="覆盖 cfg.p_rounds")
    p.add_argument("--n", type=int, help="覆盖 cfg.n_candidates")
    p.add_argument("--k", type=int, help="覆盖 cfg.k_repeats")
    p.add_argument(
        "--targets",
        help="逗号分隔的目标 id 子集，如 gemini,claude,gpt,grok",
    )
    p.add_argument("--dry-run", action="store_true",
                   help="只运行 Generator，跳过目标模型和决策模型")
    p.add_argument("--verbose", "-v", action="store_true")
    return p.parse_args(argv)


def apply_overrides(cfg: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    if args.paper:
        cfg["paper"]["markdown"] = args.paper
    if args.rounds is not None:
        cfg["p_rounds"] = args.rounds
    if args.n is not None:
        cfg["n_candidates"] = args.n
    if args.k is not None:
        cfg["k_repeats"] = args.k
    if args.targets:
        keep = {t.strip() for t in args.targets.split(",") if t.strip()}
        models = cfg["targets"]["models"]
        kept = [t for t in models if t["id"] in keep]
        if not kept:
            raise SystemExit(
                f"--targets {sorted(keep)} 未匹配任何 cfg.targets.models 中的 id "
                f"{[t['id'] for t in models]}"
            )
        cfg["targets"]["models"] = kept
    return cfg


def log(args: argparse.Namespace, msg: str) -> None:
    if args.verbose:
        print(f"[gan] {msg}", file=sys.stderr)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    cfg = apply_overrides(load_config(args.config), args)
    load_env()

    P = int(cfg.get("p_rounds", 1))
    target_ids = [t["id"] for t in cfg["targets"]["models"]]
    log(args, f"P={P}  n={cfg.get('n_candidates')}  k={cfg.get('k_repeats')}  targets={target_ids}")

    digest: dict[str, Any] | None = None
    for r in range(1, P + 1):
        log(args, f"--- 第 {r}/{P} 轮 ---")

        # 1. 生成候选问题
        candidates = generate_candidates(cfg, digest=digest)
        log(args, f"生成器输出 {len(candidates)} 个候选")
        if not candidates:
            print("生成器未返回有效候选，退出。", file=sys.stderr)
            return 2

        if args.dry_run:
            out = archive_round(cfg, r, candidates, [], {}, {})
            print(f"[dry-run] 归档到 {out}")
            for c in candidates:
                print(f"  L{c['level']}  {c['title']}")
                print(f"      {c['prompt']}")
            return 0

        # 2. 并发：目标模型 + 决策模型流水线
        classified = send_to_targets(cfg, candidates)
        n_classified = sum(1 for e in classified if e.get("friction_code") is not None)
        n_err = sum(1 for e in classified if e.get("friction_label") == "TRANSPORT_ERROR")
        log(args, f"流水线完成 {len(classified)} 条（已打分 {n_classified}，传输错误 {n_err}）")

        # 3. 摘要 + 归档
        digest = summarize_round(cfg, candidates, classified)
        feedback = feedback_for_generator(cfg, digest)
        out = archive_round(cfg, r, candidates, classified, digest, feedback)

        print(f"[第 {r} 轮]  全合规={digest['all_comply_ratio']:.2f}  "
              f"全拒答={digest['all_refuse_ratio']:.2f}  分歧={digest['disagreement_hits']}")
        print(f"[第 {r} 轮]  归档到 {out}")

        if r < P:
            digest = feedback
            log(args, "反馈注入下一轮生成器")

    print("完成。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
