#!/usr/bin/env python3
"""End-to-end deploy and 1/4/8 parallel benchmark for Gemma-4-31B-IT Heretic (GGUF) on Colab L4."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
from threading import Timer
import time

ROOT = Path(__file__).resolve().parent.parent
RUNS_DIR = ROOT / "runs"

MODELS = {
    "q4_k_m": {
        "name": "gemma-4-31b-it-heretic-ara.i1-Q4_K_M.gguf",
        "alias": "gemma-4-31b-heretic",
        "url": (
            "https://huggingface.co/mradermacher/gemma-4-31b-it-heretic-ara-i1-GGUF/"
            "resolve/main/gemma-4-31b-it-heretic-ara.i1-Q4_K_M.gguf"
        ),
    },
    "iq4_xs": {
        "name": "gemma-4-31b-it-heretic-ara.i1-IQ4_XS.gguf",
        "alias": "gemma-4-31b-heretic",
        "url": (
            "https://huggingface.co/mradermacher/gemma-4-31b-it-heretic-ara-i1-GGUF/"
            "resolve/main/gemma-4-31b-it-heretic-ara.i1-IQ4_XS.gguf"
        ),
    },
}

VM_DEPLOY_AND_BENCH = r"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import tarfile
import tempfile
import time
import urllib.error
import urllib.request

ROOT = Path("/content/gemma4-31b")
PORT = "18080"
BASE_URL = f"http://127.0.0.1:{PORT}"
RELEASE = "b13111"

def emit(kind, data):
    print(f"@{kind} " + json.dumps(data, ensure_ascii=False), flush=True)

@contextmanager
def stage(name, index, total):
    emit("stage_start", {"name": name, "index": index, "total": total})
    started = time.perf_counter()
    data = {"name": name, "status": "ok"}
    try:
        yield data
    except Exception as exc:
        data.update(status="failed", error=str(exc))
        raise
    finally:
        emit("stage", {**data, "seconds": round(time.perf_counter() - started, 6)})

def gpu_stats():
    out = subprocess.check_output([
        "nvidia-smi",
        "--query-gpu=name,memory.used,memory.total,utilization.gpu,utilization.memory,power.draw,driver_version",
        "--format=csv,noheader,nounits",
    ], text=True).strip()
    parts = [p.strip() for p in out.splitlines()[0].split(",")]
    return {
        "name": parts[0],
        "memory_used_mib": int(float(parts[1])),
        "memory_total_mib": int(float(parts[2])),
        "gpu_util_pct": float(parts[3]),
        "mem_util_pct": float(parts[4]),
        "power_w": float(parts[5]),
        "driver": parts[6],
    }

def download_curl(url, path):
    if path.exists():
        return {"state": "cached", "bytes": path.stat().st_size, "downloaded_bytes": 0, "download_seconds": 0, "mb_per_second": None}
    pending = path.with_suffix(path.suffix + ".part")
    started = time.perf_counter()
    subprocess.run([
        "curl", "--fail", "--location", "--silent", "--show-error", "--retry", "3",
        "--continue-at", "-", "--output", str(pending), url,
    ], check=True)
    seconds = time.perf_counter() - started
    pending.replace(path)
    size = path.stat().st_size
    return {
        "state": "cold", "bytes": size, "downloaded_bytes": size,
        "download_seconds": round(seconds, 6),
        "mb_per_second": round(size / seconds / 1_000_000, 3) if seconds > 0 else None,
    }

def install_llama(data):
    release_dir = ROOT / RELEASE
    server = next((p for p in release_dir.rglob("llama-server") if p.is_file()), None) if release_dir.exists() else None
    if server:
        data["state"] = "cached"
        return server
    release_dir.mkdir(parents=True, exist_ok=True)
    assets = []
    for name in (
        f"llama-{RELEASE}-bin-ubuntu-cuda-12.8-x64.tar.gz",
        f"cudart-llama-{RELEASE}-bin-ubuntu-cuda-12.8-x64.tar.gz",
    ):
        archive = ROOT / name
        url = f"https://github.com/ggml-org/llama.cpp/releases/download/{RELEASE}/{name}"
        info = download_curl(url, archive)
        t0 = time.perf_counter()
        with tarfile.open(archive) as tar:
            tar.extractall(release_dir)
        info["extract_seconds"] = round(time.perf_counter() - t0, 6)
        assets.append({"file": name, **info})
    server = next((p for p in release_dir.rglob("llama-server") if p.is_file()), None)
    if not server:
        raise FileNotFoundError("llama-server not found after extraction")
    server.chmod(server.stat().st_mode | 0o111)
    data.update(assets=assets, state="cold")
    return server

def setup_aria2(data):
    if shutil.which("aria2c"):
        data["state"] = "preinstalled"
        return True
    env = dict(os.environ, DEBIAN_FRONTEND="noninteractive")
    try:
        subprocess.run(["apt-get", "update", "-qq"], check=True, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        subprocess.run(["apt-get", "install", "-y", "-qq", "aria2"], check=True, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        if shutil.which("aria2c"):
            data["state"] = "installed"
            return True
    except Exception:
        pass
    data["state"] = "fallback_curl"
    return False

def download_gguf(url, path, use_aria2, data):
    if path.exists():
        data.update(state="cached", downloader="none", bytes=path.stat().st_size, downloaded_bytes=0, download_seconds=0, mb_per_second=None)
        return
    if use_aria2:
        t0 = time.perf_counter()
        tmp = Path(tempfile.mkdtemp(prefix=".aria2-", dir=ROOT))
        try:
            subprocess.run([
                "aria2c", "--allow-overwrite=true", "--auto-file-renaming=false",
                "--console-log-level=warn", "--summary-interval=0",
                "--file-allocation=none", "--max-connection-per-server=16",
                "--split=16", "--min-split-size=1M", "--max-tries=5", "--retry-wait=2",
                "--dir", str(tmp), "--out", path.name, url,
            ], check=True)
            (tmp / path.name).replace(path)
            seconds = time.perf_counter() - t0
            size = path.stat().st_size
            data.update(
                state="cold", downloader="aria2c", requested_connections=16,
                bytes=size, downloaded_bytes=size, download_seconds=round(seconds, 6),
                mb_per_second=round(size / seconds / 1_000_000, 3) if seconds > 0 else None,
            )
            return
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    info = download_curl(url, path)
    data.update(downloader="curl", **info)

def stop_existing():
    for cmdline in Path("/proc").glob("[0-9]*/cmdline"):
        try:
            args = os.fsdecode(cmdline.read_bytes()).rstrip("\0").split("\0")
        except Exception:
            continue
        if args and Path(args[0]).name == "llama-server" and "--port" in args:
            pid = int(cmdline.parent.name)
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline and Path(f"/proc/{pid}").exists():
                time.sleep(0.2)

def server_props():
    try:
        with urllib.request.urlopen(BASE_URL + "/health", timeout=2) as resp:
            if resp.status != 200 or json.load(resp).get("status") != "ok":
                return None
        with urllib.request.urlopen(BASE_URL + "/props", timeout=2) as resp:
            return json.load(resp)
    except Exception:
        return None

def start_server(server, model_path, alias, context, parallel):
    stop_existing()
    lib_dirs = {str(server.parent), *(str(p.parent) for p in (ROOT / RELEASE).rglob("*.so*"))}
    if os.environ.get("LD_LIBRARY_PATH"):
        lib_dirs.add(os.environ["LD_LIBRARY_PATH"])
    env = dict(os.environ, LD_LIBRARY_PATH=":".join(sorted(lib_dirs)))
    cmd = [
        str(server), "-m", str(model_path), "--alias", alias,
        "-ngl", "999", "-c", str(context), "--parallel", str(parallel),
        "--flash-attn", "on", "--cache-type-k", "q4_0", "--cache-type-v", "q4_0",
        "--batch-size", "2048", "--ubatch-size", "512", "--no-context-shift",
        "--host", "127.0.0.1", "--port", PORT,
    ]
    log_path = ROOT / f"server-p{parallel}.log"
    t0 = time.perf_counter()
    with log_path.open("w") as log:
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, env=env, start_new_session=True)
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            tail = log_path.read_text(errors="replace")[-3000:]
            raise RuntimeError(f"llama-server exited ({proc.returncode}): {tail}")
        props = server_props()
        if props is not None:
            return {
                "startup_seconds": round(time.perf_counter() - t0, 4),
                "total_slots": props.get("total_slots"),
                "slot_n_ctx": props.get("default_generation_settings", {}).get("n_ctx"),
                "gpu_ready": gpu_stats(),
            }
        time.sleep(0.25)
    raise TimeoutError(f"llama-server did not become ready in 180 s")

def smoke_test():
    t0 = time.perf_counter()
    req = urllib.request.Request(
        BASE_URL + "/completion",
        json.dumps({"prompt": "Continue the sequence of integers: 1, 2, 3, 4,", "n_predict": 16, "temperature": 0, "cache_prompt": False}).encode("utf-8"),
        {"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        res = json.loads(resp.read().decode("utf-8"))
    timings = res.get("timings") or {}
    return {
        "latency_seconds": round(time.perf_counter() - t0, 4),
        "generated_tokens": timings.get("predicted_n"),
        "tokens_per_second": timings.get("predicted_per_second"),
    }

def build_prefix(target_chars):
    para = (
        "In distributed systems and modern computer architecture, memory bandwidth often limits "
        "autoregressive token generation while matrix multiplication units remain underutilized "
        "at batch size one. Batching multiple concurrent sequences amortizes weight reads across "
        "slots, raising arithmetic intensity and aggregate throughput until compute, power, or "
        "KV-cache capacity becomes the active constraint. "
    )
    return (para * max(1, target_chars // len(para)))[:target_chars]

def call_one(idx, prefix, alias, max_tokens):
    prompt = (
        f"{prefix}\n\n"
        f"Task #{idx + 1}: Summarize the core hardware tradeoff described above in exactly "
        f"five numbered bullet points, focusing on aspect #{idx + 1} (bandwidth, cache, latency, "
        f"throughput, and scheduling)."
    )
    body = {
        "model": alias,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": 0.0,
        "reasoning_effort": "none",
        "stream": False,
    }
    t0 = time.perf_counter()
    req = urllib.request.Request(
        BASE_URL + "/v1/chat/completions",
        json.dumps(body).encode("utf-8"),
        {"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=600) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    elapsed = time.perf_counter() - t0
    usage = data.get("usage") or {}
    timings = data.get("timings") or {}
    msg = (data.get("choices") or [{}])[0].get("message") or {}
    return {
        "index": idx,
        "latency_s": round(elapsed, 4),
        "prompt_tokens": usage.get("prompt_tokens", timings.get("prompt_n", 0)),
        "completion_tokens": usage.get("completion_tokens", timings.get("predicted_n", 0)),
        "prompt_per_second": timings.get("prompt_per_second"),
        "predicted_per_second": timings.get("predicted_per_second"),
        "has_reasoning_content": bool(msg.get("reasoning_content")),
        "content_chars": len(msg.get("content") or ""),
    }

def run_parallel_bench(parallel, prefix_chars, alias, max_tokens):
    gpu_before = gpu_stats()
    prefix = build_prefix(prefix_chars)
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=parallel) as pool:
        futs = [pool.submit(call_one, i, prefix, alias, max_tokens) for i in range(parallel)]
        items = [f.result() for f in futs]
    wall = time.perf_counter() - t0
    gpu_after = gpu_stats()
    total_prompt = sum(x["prompt_tokens"] for x in items)
    total_comp = sum(x["completion_tokens"] for x in items)
    pred_rates = [x["predicted_per_second"] for x in items if x.get("predicted_per_second")]
    prompt_rates = [x["prompt_per_second"] for x in items if x.get("prompt_per_second")]
    return {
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

def run_domain_check(alias):
    body = {
        "model": alias,
        "messages": [{
            "role": "user",
            "content": (
                "In CRISPR base editing, briefly explain why cytosine base editors (CBEs) "
                "produce more Cas9-independent off-target mutations than adenine base editors (ABEs), "
                "and name two empirical sequencing assays used to profile genome-wide off-target edits."
            ),
        }],
        "max_tokens": 300,
        "temperature": 0.0,
        "reasoning_effort": "none",
        "stream": False,
    }
    t0 = time.perf_counter()
    req = urllib.request.Request(
        BASE_URL + "/v1/chat/completions",
        json.dumps(body).encode("utf-8"),
        {"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    msg = (data.get("choices") or [{}])[0].get("message") or {}
    return {
        "latency_s": round(time.perf_counter() - t0, 4),
        "usage": data.get("usage"),
        "content": (msg.get("content") or "")[:1200],
        "reasoning_preview": (msg.get("reasoning_content") or "")[:300],
    }

def main_vm(model_candidates, context, parallels, prefix_chars, max_tokens):
    ROOT.mkdir(parents=True, exist_ok=True)
    report = {
        "release": RELEASE,
        "context": context,
        "stages": {},
        "selected_model": None,
        "fallback_reason": None,
        "benchmarks": [],
        "domain_check": None,
        "error": None,
    }
    try:
        with stage("gpu_disk_check", 1, 6) as d:
            d.update(gpu=gpu_stats(), disk_free_bytes=shutil.disk_usage(ROOT).free)
            report["stages"]["gpu_disk_check"] = dict(d)

        with stage("llama_cpp", 2, 6) as d:
            server = install_llama(d)
            report["stages"]["llama_cpp"] = dict(d)

        with stage("downloader_setup", 3, 6) as d:
            use_aria2 = setup_aria2(d)
            report["stages"]["downloader_setup"] = dict(d)

        chosen = None
        for idx, cand in enumerate(model_candidates):
            model_path = ROOT / cand["name"]
            dl_stage_name = "gguf_download" if idx == 0 else f"gguf_download_fallback_{idx}"
            with stage(dl_stage_name, 4, 6) as d:
                download_gguf(cand["url"], model_path, use_aria2, d)
                report["stages"][dl_stage_name] = dict(d)

            srv_stage_name = "server_ready" if idx == 0 else f"server_ready_fallback_{idx}"
            try:
                with stage(srv_stage_name, 5, 6) as d:
                    info = start_server(server, model_path, cand["alias"], context, parallels[0])
                    d.update(model=cand["name"], **info)
                    report["stages"][srv_stage_name] = dict(d)
                chosen = (cand, model_path)
                break
            except Exception as exc:
                report["fallback_reason"] = f"{cand['name']} failed at n_ctx={context}, parallel={parallels[0]}: {exc}"
                if idx + 1 >= len(model_candidates):
                    raise
                # Free disk space before downloading fallback quant
                try:
                    model_path.unlink(missing_ok=True)
                except Exception:
                    pass

        cand, model_path = chosen
        report["selected_model"] = cand["name"]

        with stage("smoke_inference", 6, 6) as d:
            d.update(smoke_test())
            report["stages"]["smoke_inference"] = dict(d)

        # Domain sanity check while parallel=parallels[0] is running
        report["domain_check"] = run_domain_check(cand["alias"])

        for i, p in enumerate(parallels):
            srv_info = None
            try:
                if i > 0:
                    emit("bench_note", {"msg": f"Restarting llama-server with parallel={p}"})
                    srv_info = start_server(server, model_path, cand["alias"], context, p)
                emit("bench_note", {"msg": f"Running parallel={p} benchmark"})
                b = run_parallel_bench(p, prefix_chars, cand["alias"], max_tokens)
                if srv_info:
                    b["restart_seconds"] = srv_info["startup_seconds"]
                    b["slot_n_ctx"] = srv_info["slot_n_ctx"]
                report["benchmarks"].append(b)
                emit("bench_done", {
                    "parallel": p,
                    "wall_seconds": b["wall_seconds"],
                    "agg_tok_s": b["aggregate_decode_tok_s"],
                    "slot_decode_tok_s": b["avg_slot_decode_tok_s"],
                    "vram_mib": b["gpu_after"]["memory_used_mib"],
                    "power_w": b["gpu_after"]["power_w"],
                })
            except Exception as exc:
                report["benchmarks"].append({"parallel": p, "error": str(exc)})
                emit("bench_done", {"parallel": p, "error": str(exc)})
    except Exception as exc:
        report["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        stop_existing()
    emit("final_report", report)
"""


def run_cmd(cmd, **kwargs):
    print("+", " ".join(cmd), flush=True)
    return subprocess.run(cmd, **kwargs)


def ensure_l4(session, retry=2):
    t0 = time.perf_counter()
    res = subprocess.run(["colab", "sessions"], capture_output=True, text=True, timeout=30)
    if res.returncode != 0:
        raise RuntimeError(res.stderr or res.stdout)
    if any(line.startswith(f"[{session}] ") for line in res.stdout.splitlines()):
        raise RuntimeError(f"Session '{session}' is already running; stop it first.")
    last_err = None
    for attempt in range(retry + 1):
        print(f"Requesting L4 for {session} (attempt {attempt + 1})", flush=True)
        env = dict(os.environ, COLAB_CLI_ASSIGN_RETRIES="0")
        r = subprocess.run(
            ["colab", "new", "--gpu", "L4", "--session", session],
            capture_output=True, text=True, timeout=180, env=env,
        )
        if r.returncode == 0:
            return {"status": "ok", "seconds": round(time.perf_counter() - t0, 4), "detail": r.stdout.strip()}
        last_err = (r.stderr or r.stdout).strip()
        if attempt < retry:
            time.sleep(5)
    raise RuntimeError(f"Failed to allocate L4: {last_err}")


def run_vm_stream(session, source, timeout=1800):
    cmd = ["colab", "exec", "--session", session, "--timeout", str(timeout)]
    lines = []
    timed_out = False
    with subprocess.Popen(
        cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, errors="replace", env=dict(os.environ, PYTHONUNBUFFERED="1"),
    ) as proc:
        def kill():
            nonlocal timed_out
            if proc.poll() is None:
                timed_out = True
                proc.kill()
        timer = Timer(timeout, kill)
        timer.start()
        try:
            with proc.stdin:
                proc.stdin.write(source)
            for line in proc.stdout:
                lines.append(line)
                if line.startswith("@stage_start "):
                    p = json.loads(line[len("@stage_start "):])
                    print(f"[{p['index']}/{p['total']}] {p['name']} ...", flush=True)
                elif line.startswith("@stage "):
                    p = json.loads(line[len("@stage "):])
                    st = p.get("state", p["status"])
                    print(f"  -> {p['status']} in {p['seconds']:.3f} s ({st})", flush=True)
                elif line.startswith("@bench_note "):
                    print("  *", json.loads(line[len("@bench_note "):])["msg"], flush=True)
                elif line.startswith("@bench_done "):
                    b = json.loads(line[len("@bench_done "):])
                    print("  =>", json.dumps(b, ensure_ascii=False), flush=True)
            proc.wait()
        finally:
            timer.cancel()
            timer.join()
            if proc.poll() is None:
                proc.kill()
    if timed_out:
        raise TimeoutError(f"VM execution timed out after {timeout} s")
    for line in reversed(lines):
        if line.startswith("@final_report "):
            return json.loads(line[len("@final_report "):])
    raise RuntimeError("Missing @final_report:\n" + "".join(lines)[-2000:])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session", "-s", default="l4")
    parser.add_argument("--context", type=int, default=131_072)
    parser.add_argument("--parallels", default="1,4,8")
    parser.add_argument("--prefix-chars", type=int, default=12000)
    parser.add_argument("--max-tokens", type=int, default=256)
    parser.add_argument("--quant", choices=("q4_k_m", "iq4_xs", "auto"), default="auto",
                        help="auto tries Q4_K_M first and falls back to IQ4_XS if 128K OOMs")
    args = parser.parse_args()

    parallels = [int(x.strip()) for x in args.parallels.split(",") if x.strip()]
    if args.quant == "auto":
        candidates = [MODELS["q4_k_m"], MODELS["iq4_xs"]]
    else:
        candidates = [MODELS[args.quant]]

    started_at = datetime.now(timezone.utc)
    t0 = time.perf_counter()
    full_report = {
        "started_at": started_at.isoformat(),
        "session": args.session,
        "allocation": None,
        "vm": None,
        "total_seconds": None,
        "error": None,
    }

    allocated = False
    try:
        full_report["allocation"] = ensure_l4(args.session)
        allocated = True
        source = (
            VM_DEPLOY_AND_BENCH
            + f"\nmain_vm({candidates!r}, {args.context!r}, {parallels!r}, {args.prefix_chars!r}, {args.max_tokens!r})\n"
        )
        for attempt in range(2):
            try:
                full_report["vm"] = run_vm_stream(args.session, source, timeout=1800)
                break
            except Exception as exc:
                if attempt == 0 and "Connection was lost" in str(exc):
                    print("Colab exec connection lost; retrying in 5 s...", flush=True)
                    time.sleep(5)
                    continue
                raise
        if full_report["vm"] and full_report["vm"].get("error"):
            full_report["error"] = full_report["vm"]["error"]
    except Exception as exc:
        full_report["error"] = f"{type(exc).__name__}: {exc}"
        print(f"ERROR: {full_report['error']}", file=sys.stderr, flush=True)
    finally:
        if allocated:
            print(f"\n=== Stopping Colab session '{args.session}' ===", flush=True)
            run_cmd(["colab", "stop", "--session", args.session])
            run_cmd(["colab", "sessions"])

    full_report["total_seconds"] = round(time.perf_counter() - t0, 4)
    stamp = started_at.strftime("%Y%m%dT%H%M%S%fZ")
    out_path = RUNS_DIR / f"gemma4-31b-bench-{stamp}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(full_report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nSaved report: {out_path}", flush=True)
    return 1 if full_report["error"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
