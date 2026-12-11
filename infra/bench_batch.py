#!/usr/bin/env python3
"""Benchmark llama-server --parallel 1/4/8 throughput on Colab L4 and verify /v1/batch, then stop L4."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
UP_SCRIPT = Path(__file__).with_name("up.py")
PROXY_SCRIPT = Path(__file__).with_name("local_proxy.py")
RUNS_DIR = ROOT / "runs"

VM_BENCH_SCRIPT = r"""
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
import time
import urllib.request

def gpu_stats():
    out = subprocess.check_output(
        [
            "nvidia-smi",
            "--query-gpu=memory.used,memory.total,utilization.gpu,utilization.memory,power.draw",
            "--format=csv,noheader,nounits",
        ],
        text=True,
    ).strip()
    parts = [p.strip() for p in out.splitlines()[0].split(",")]
    return {
        "memory_used_mib": int(float(parts[0])),
        "memory_total_mib": int(float(parts[1])),
        "gpu_util_pct": float(parts[2]),
        "mem_util_pct": float(parts[3]),
        "power_w": float(parts[4]),
    }

def build_prefix(target_chars):
    para = (
        "In distributed systems and modern computer architecture, memory bandwidth often limits "
        "autoregressive token generation while matrix multiplication units remain underutilized "
        "at batch size one. Batching multiple concurrent sequences amortizes weight reads across "
        "slots, raising arithmetic intensity and aggregate throughput until compute, power, or "
        "KV-cache capacity becomes the active constraint. "
    )
    repeats = max(1, target_chars // len(para))
    return (para * repeats)[:target_chars]

def call_one(idx, prefix, max_tokens, host, port):
    prompt = (
        f"{prefix}\n\n"
        f"Task #{idx + 1}: Summarize the core hardware tradeoff described above in exactly "
        f"five numbered bullet points, focusing on aspect #{idx + 1} (bandwidth, cache, latency, "
        f"throughput, and scheduling)."
    )
    body = {
        "model": "qwen3.8-27b-uncensored",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": 0.0,
        "reasoning_effort": "none",
        "stream": False,
    }
    started = time.perf_counter()
    url = f"http://{host}:{port}/v1/chat/completions"
    req = urllib.request.Request(
        url,
        json.dumps(body).encode("utf-8"),
        {"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=600) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    elapsed = time.perf_counter() - started
    usage = data.get("usage") or {}
    timings = data.get("timings") or {}
    return {
        "index": idx,
        "latency_s": round(elapsed, 4),
        "prompt_tokens": usage.get("prompt_tokens", timings.get("prompt_n", 0)),
        "completion_tokens": usage.get("completion_tokens", timings.get("predicted_n", 0)),
        "prompt_per_second": timings.get("prompt_per_second"),
        "predicted_per_second": timings.get("predicted_per_second"),
    }

def run_bench(parallel, prefix_chars, max_tokens, host="127.0.0.1", port=18080):
    gpu_before = gpu_stats()
    prefix = build_prefix(prefix_chars)
    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=parallel) as pool:
        futs = [pool.submit(call_one, i, prefix, max_tokens, host, port) for i in range(parallel)]
        items = [f.result() for f in futs]
    wall = time.perf_counter() - started
    gpu_after = gpu_stats()
    total_prompt = sum(x["prompt_tokens"] for x in items)
    total_comp = sum(x["completion_tokens"] for x in items)
    pred_rates = [x["predicted_per_second"] for x in items if x.get("predicted_per_second")]
    prompt_rates = [x["prompt_per_second"] for x in items if x.get("prompt_per_second")]
    report = {
        "parallel": parallel,
        "wall_seconds": round(wall, 4),
        "total_prompt_tokens": total_prompt,
        "total_completion_tokens": total_comp,
        "aggregate_decode_tok_s": round(total_comp / wall, 2) if wall > 0 else 0.0,
        "avg_slot_decode_tok_s": round(sum(pred_rates) / len(pred_rates), 2) if pred_rates else None,
        "avg_slot_prefill_tok_s": round(sum(prompt_rates) / len(prompt_rates), 2) if prompt_rates else None,
        "gpu_before": gpu_before,
        "gpu_after": gpu_after,
        "items": items,
    }
    print("@bench " + json.dumps(report, ensure_ascii=False), flush=True)
"""


def run_cmd(cmd, **kwargs):
    print("+", " ".join(cmd), flush=True)
    return subprocess.run(cmd, **kwargs)


def wait_port(host, port, timeout=10.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.25):
                return True
        except OSError:
            time.sleep(0.1)
    return False


def bench_one_level(session, parallel, prefix_chars, max_tokens):
    source = VM_BENCH_SCRIPT + f"\nrun_bench({parallel}, {prefix_chars}, {max_tokens})\n"
    res = subprocess.run(
        ["colab", "exec", "-s", session, "--timeout", "900"],
        input=source,
        capture_output=True,
        text=True,
        timeout=915,
    )
    if res.returncode != 0:
        raise RuntimeError(f"VM bench failed (parallel={parallel}): {res.stderr or res.stdout}")
    for line in res.stdout.splitlines():
        if line.startswith("@bench "):
            return json.loads(line[len("@bench "):])
    raise RuntimeError(f"Missing @bench output for parallel={parallel}:\n{res.stdout[-1000:]}")


def verify_proxy_batch(session, port=18080, n=8):
    host = "127.0.0.1"
    proxy = subprocess.Popen(
        [sys.executable, "-u", str(PROXY_SCRIPT), "--session", session, "--port", str(port)],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        if not wait_port(host, port, timeout=10.0):
            raise RuntimeError("Local proxy did not start listening")
        prompts = [
            "What is 17 * 23? Answer with the number and one short sentence.",
            "Explain Python list comprehension in two short sentences.",
            "What is the capital of Japan and its approximate population?",
            "State the time complexity of binary search and why.",
            "Explain the difference between TCP and UDP in two short sentences.",
            "What is the derivative of x^3 + 2x? Show one brief step.",
            "Name three sorting algorithms with O(n log n) average complexity.",
            "Explain what a hash collision is in two short sentences.",
        ][:n]
        payload = {
            "max_workers": n,
            "requests": [
                {
                    "model": "qwen3.8-27b-uncensored",
                    "messages": [{"role": "user", "content": p}],
                    "max_tokens": 128,
                    "temperature": 0.0,
                    "reasoning_effort": "none",
                    "stream": False,
                }
                for p in prompts
            ],
        }
        url = f"http://{host}:{port}/v1/batch"
        req = Request(
            url,
            json.dumps(payload).encode("utf-8"),
            {"Content-Type": "application/json"},
            method="POST",
        )
        t0 = time.perf_counter()
        with urlopen(req, timeout=300) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        client_wall = round(time.perf_counter() - t0, 4)
        results = body.get("results", [])
        ok_count = sum(1 for r in results if r.get("status") == 200)
        ordered = [r.get("index") for r in results] == list(range(len(prompts)))
        sum_lat = round(sum(r.get("latency_s", 0.0) for r in results), 4)
        vm_wall = body.get("wall_seconds", 0.0)
        return {
            "n_requests": len(prompts),
            "ok_count": ok_count,
            "ordered": ordered,
            "client_wall_seconds": client_wall,
            "vm_wall_seconds": vm_wall,
            "sum_latency_seconds": sum_lat,
            "effective_speedup": round(sum_lat / vm_wall, 2) if vm_wall > 0 else 0.0,
        }
    finally:
        proxy.terminate()
        try:
            proxy.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proxy.kill()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session", "-s", default="l4")
    parser.add_argument("--context", type=int, default=131_072)
    parser.add_argument("--parallels", default="1,4,8", help="Comma-separated parallel levels")
    parser.add_argument("--prefix-chars", type=int, default=12000, help="Approx 3000 tokens prefix")
    parser.add_argument("--max-tokens", type=int, default=256)
    parser.add_argument("--keep-alive", action="store_true", help="Do not stop Colab session on exit")
    args = parser.parse_args()

    levels = [int(x.strip()) for x in args.parallels.split(",") if x.strip()]
    started_at = datetime.now(timezone.utc)
    report = {
        "started_at": started_at.isoformat(),
        "session": args.session,
        "context": args.context,
        "prefix_chars": args.prefix_chars,
        "max_tokens": args.max_tokens,
        "benchmarks": [],
        "batch_proxy_e2e": None,
        "error": None,
    }

    try:
        for idx, p in enumerate(levels):
            cmd = [
                sys.executable, "-u", str(UP_SCRIPT),
                "--gpu", "L4", "--session", args.session,
                "--context", str(args.context),
                "--parallel", str(p),
                "--retry", "2",
            ]
            if idx > 0:
                cmd.extend(["--reuse", "--restart"])
            res = run_cmd(cmd, cwd=ROOT)
            if res.returncode != 0:
                raise RuntimeError(f"up.py failed for parallel={p} (rc={res.returncode})")

            print(f"\n=== Running VM benchmark: parallel={p} ===", flush=True)
            b = bench_one_level(args.session, p, args.prefix_chars, args.max_tokens)
            report["benchmarks"].append(b)
            print(
                f"parallel={p} | wall={b['wall_seconds']}s | total_tok={b['total_completion_tokens']} | "
                f"agg={b['aggregate_decode_tok_s']} tok/s | slot_decode={b['avg_slot_decode_tok_s']} tok/s | "
                f"vram={b['gpu_after']['memory_used_mib']}/{b['gpu_after']['memory_total_mib']} MiB",
                flush=True,
            )

        if levels:
            last_p = levels[-1]
            print(f"\n=== Verifying local_proxy POST /v1/batch (n={last_p}) ===", flush=True)
            report["batch_proxy_e2e"] = verify_proxy_batch(args.session, n=last_p)
            print(json.dumps(report["batch_proxy_e2e"], indent=2), flush=True)
    except Exception as exc:
        report["error"] = f"{type(exc).__name__}: {exc}"
        print(f"ERROR: {report['error']}", file=sys.stderr, flush=True)
    finally:
        if not args.keep_alive:
            print(f"\n=== Stopping Colab session '{args.session}' ===", flush=True)
            run_cmd(["colab", "stop", "--session", args.session])
            run_cmd(["colab", "sessions"])

    stamp = started_at.strftime("%Y%m%dT%H%M%S%fZ")
    out_path = RUNS_DIR / f"l4-batch-bench-{stamp}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("\n| parallel | wall (s) | completion tok | agg tok/s | avg slot decode | VRAM (MiB) | power (W) |")
    print("|---:|---:|---:|---:|---:|---:|---:|")
    for b in report["benchmarks"]:
        g = b["gpu_after"]
        print(
            f"| {b['parallel']} | {b['wall_seconds']:.2f} | {b['total_completion_tokens']} | "
            f"{b['aggregate_decode_tok_s']:.2f} | {b['avg_slot_decode_tok_s']} | "
            f"{g['memory_used_mib']}/{g['memory_total_mib']} | {g['power_w']} |"
        )
    print(f"\nSaved report: {out_path}")
    return 1 if report["error"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
