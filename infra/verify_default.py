#!/usr/bin/env python3
"""End-to-end verification of the default Gemma 4 31B deployment (run_all.py -> proxy -> hot-switch parallel=4 -> /v1/batch -> cleanup)."""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
RUNS_DIR = ROOT / "runs"
HOST = "127.0.0.1"
PORT = 18080
BASE = f"http://{HOST}:{PORT}"
SESSION = "l4"


def run_cmd(cmd, **kwargs):
    print("+", " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=ROOT, **kwargs)


def stop_local_proxy():
    try:
        out = subprocess.check_output(["lsof", "-ti", f"tcp:{PORT}"], text=True).strip()
    except subprocess.CalledProcessError:
        return []
    killed = []
    for line in out.splitlines():
        pid = int(line.strip())
        try:
            os.kill(pid, signal.SIGTERM)
            killed.append(pid)
        except ProcessLookupError:
            pass
    if killed:
        time.sleep(0.5)
    return killed


def http_json(path, payload=None, timeout=180):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json"} if data is not None else {}
    req = Request(BASE + path, data=data, headers=headers, method="POST" if data is not None else "GET")
    t0 = time.perf_counter()
    with urlopen(req, timeout=timeout) as resp:
        body = json.loads(resp.read().decode("utf-8"))
        return resp.status, round(time.perf_counter() - t0, 4), body


def main():
    started_at = datetime.now(timezone.utc)
    t0 = time.perf_counter()
    report = {
        "started_at": started_at.isoformat(),
        "default_run_all": None,
        "status_p1": None,
        "models_endpoint": None,
        "single_chat": None,
        "duplicate_guard": None,
        "hotswitch_p4": None,
        "status_p4": None,
        "batch_p4": None,
        "cleanup": None,
        "total_seconds": None,
        "error": None,
    }

    try:
        # 1. Zero-argument default launch: python3 run_all.py
        t1 = time.perf_counter()
        r1 = run_cmd([sys.executable, "-u", "run_all.py"])
        report["default_run_all"] = {
            "returncode": r1.returncode,
            "seconds": round(time.perf_counter() - t1, 4),
        }
        if r1.returncode != 0:
            raise RuntimeError(f"Default run_all.py failed with rc={r1.returncode}")

        # 2. Check status
        r_st1 = run_cmd([sys.executable, "infra/up.py", "--status"], capture_output=True, text=True)
        print(r_st1.stdout, end="", flush=True)
        report["status_p1"] = {"returncode": r_st1.returncode, "output": r_st1.stdout.strip()}
        if r_st1.returncode != 0 or "gemma-4-31b-it-heretic-ara.i1-IQ4_XS.gguf" not in r_st1.stdout:
            raise RuntimeError(f"Unexpected status after default launch: {r_st1.stdout}")

        # 3. Verify /v1/models and single-slot chat through local proxy
        st_m, lat_m, body_m = http_json("/v1/models", timeout=30)
        report["models_endpoint"] = {
            "status": st_m,
            "latency_s": lat_m,
            "ids": [m.get("id") for m in (body_m.get("data") or [])],
        }
        st_c, lat_c, body_c = http_json(
            "/v1/chat/completions",
            {
                "model": "gemma-4-31b-heretic",
                "messages": [{"role": "user", "content": "What is 19 * 21? Reply with the number and one brief sentence."}],
                "max_tokens": 64,
                "temperature": 0.0,
                "reasoning_effort": "none",
                "stream": False,
            },
            timeout=120,
        )
        msg = (body_c.get("choices") or [{}])[0].get("message") or {}
        timings = body_c.get("timings") or {}
        report["single_chat"] = {
            "status": st_c,
            "latency_s": lat_c,
            "content": (msg.get("content") or "").strip(),
            "usage": body_c.get("usage"),
            "predicted_per_second": timings.get("predicted_per_second"),
        }
        if st_c != 200 or "399" not in report["single_chat"]["content"]:
            raise RuntimeError(f"Single chat check unexpected: {report['single_chat']}")

        # 4. Verify duplicate launch guard
        t_dup = time.perf_counter()
        r_dup = run_cmd([sys.executable, "run_all.py"], capture_output=True, text=True)
        report["duplicate_guard"] = {
            "returncode": r_dup.returncode,
            "seconds": round(time.perf_counter() - t_dup, 4),
            "blocked": r_dup.returncode != 0 and "already running" in (r_dup.stdout + r_dup.stderr),
        }
        if not report["duplicate_guard"]["blocked"]:
            raise RuntimeError(f"Duplicate launch was not blocked: rc={r_dup.returncode} out={r_dup.stdout}")

        # 5. Hot-switch to --parallel 4 (still default gemma4, no --model needed)
        t_hs = time.perf_counter()
        r_hs = run_cmd([sys.executable, "-u", "infra/up.py", "--reuse", "--restart", "--parallel", "4"])
        report["hotswitch_p4"] = {
            "returncode": r_hs.returncode,
            "seconds": round(time.perf_counter() - t_hs, 4),
        }
        if r_hs.returncode != 0:
            raise RuntimeError(f"Hot-switch to parallel=4 failed with rc={r_hs.returncode}")

        r_st4 = run_cmd([sys.executable, "infra/up.py", "--status"], capture_output=True, text=True)
        print(r_st4.stdout, end="", flush=True)
        report["status_p4"] = {"returncode": r_st4.returncode, "output": r_st4.stdout.strip()}

        # 6. End-to-end POST /v1/batch with 4 concurrent requests
        prompts = [
            "What is 17 * 23? Reply with the number and one short sentence.",
            "Explain Python list comprehension in two short sentences.",
            "What is the capital of Japan and its approximate population?",
            "State the time complexity of binary search and why.",
        ]
        st_b, lat_b, body_b = http_json(
            "/v1/batch",
            {
                "max_workers": 4,
                "requests": [
                    {
                        "model": "gemma-4-31b-heretic",
                        "messages": [{"role": "user", "content": p}],
                        "max_tokens": 128,
                        "temperature": 0.0,
                        "reasoning_effort": "none",
                        "stream": False,
                    }
                    for p in prompts
                ],
            },
            timeout=300,
        )
        results = body_b.get("results") or []
        ok_count = sum(1 for x in results if x.get("status") == 200)
        ordered = [x.get("index") for x in results] == list(range(len(prompts)))
        sum_lat = round(sum(x.get("latency_s", 0.0) for x in results), 4)
        vm_wall = body_b.get("wall_seconds", 0.0)
        report["batch_p4"] = {
            "http_status": st_b,
            "n_requests": len(prompts),
            "ok_count": ok_count,
            "ordered": ordered,
            "client_wall_seconds": lat_b,
            "vm_wall_seconds": vm_wall,
            "sum_latency_seconds": sum_lat,
            "effective_speedup": round(sum_lat / vm_wall, 2) if vm_wall > 0 else 0.0,
        }
        if st_b != 200 or ok_count != 4 or not ordered:
            raise RuntimeError(f"Batch p4 check failed: {report['batch_p4']}")
    except Exception as exc:
        report["error"] = f"{type(exc).__name__}: {exc}"
        print(f"ERROR: {report['error']}", file=sys.stderr, flush=True)
    finally:
        killed = stop_local_proxy()
        r_stop = run_cmd(["colab", "stop", "--session", SESSION], capture_output=True, text=True)
        r_sess = run_cmd(["colab", "sessions"], capture_output=True, text=True)
        report["cleanup"] = {
            "proxy_pids_killed": killed,
            "stop_rc": r_stop.returncode,
            "sessions_after": r_sess.stdout.strip(),
        }
        print(r_sess.stdout, end="", flush=True)

    report["total_seconds"] = round(time.perf_counter() - t0, 4)
    stamp = started_at.strftime("%Y%m%dT%H%M%S%fZ")
    out_path = RUNS_DIR / f"gemma4-default-e2e-{stamp}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nSaved report: {out_path}", flush=True)
    return 1 if report["error"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
