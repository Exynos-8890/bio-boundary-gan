#!/usr/bin/env python3
"""Deploy llama-server to Colab or check an existing service."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
from threading import Timer
import time

VM_SCRIPT = Path(__file__).with_name("vm_llama_server.py")
RUNS_DIR = VM_SCRIPT.resolve().parent.parent / "runs"
PROBE = """
import json
import urllib.request

base = "http://127.0.0.1:18080"
with urllib.request.urlopen(base + "/health", timeout=5) as response:
    health = json.load(response)["status"]
with urllib.request.urlopen(base + "/props", timeout=5) as response:
    props = json.load(response)
    context = props["default_generation_settings"]["n_ctx"]
    slots = props.get("total_slots", 1)
    model_path = props.get("model_path", "")
print("@status " + json.dumps({"health": health, "context": context, "slots": slots, "model_path": model_path}), flush=True)
"""


def elapsed(start):
    return round(time.perf_counter() - start, 6)


def colab(*args, timeout, source=None, env=None):
    return subprocess.run(
        ["colab", *args], input=source, stdin=subprocess.DEVNULL if source is None else None,
        capture_output=True, text=True, timeout=timeout, env=env,
    )


def command_error(result):
    return (result.stderr or result.stdout).strip() or f"Colab CLI exited with {result.returncode}"


def ensure_gpu(gpu, session, retry, timeout, allow_existing=False):
    started = time.perf_counter()
    deadline = started + timeout
    attempts = []
    report = {"gpu": gpu, "session": session, "endpoint": None, "attempts": attempts,
              "status": "failed", "state": "failed", "error": None}

    def remaining():
        seconds = deadline - time.perf_counter()
        if seconds <= 0:
            raise TimeoutError("GPU allocation deadline elapsed")
        return seconds

    try:
        for index in range(retry + 2):
            result = colab("sessions", timeout=min(30, remaining()))
            if result.returncode:
                raise RuntimeError(command_error(result))
            prefix = f"[{session}] "
            match = next((line for line in result.stdout.splitlines() if line.startswith(prefix)), None)
            if match:
                endpoint, hardware, *_ = match[len(prefix):].split(" | ")
                if not attempts and not allow_existing:
                    raise RuntimeError(
                        f"Session '{session}' is already running ({endpoint}, {hardware}). "
                        f"Refusing to launch duplicate server; stop it first or pass --reuse."
                    )
                if hardware != f"Hardware: {gpu}":
                    raise RuntimeError(f"Session {session} has {hardware}, expected {gpu}")
                report.update(endpoint=endpoint, status="ok", state="allocated" if attempts else "reused", error=None)
                break
            if index > retry:
                break

            print(f"Requesting {gpu} for {session} (attempt {index + 1})", flush=True)
            attempt_started = time.perf_counter()
            env = dict(os.environ, COLAB_CLI_ASSIGN_RETRIES="0")
            try:
                result = colab("new", "--gpu", gpu, "--session", session, timeout=remaining(), env=env)
                attempt = {"exit_code": result.returncode,
                           "detail": command_error(result) if result.returncode else result.stdout.strip()}
            except subprocess.TimeoutExpired:
                attempt = {"exit_code": None, "detail": "colab new timed out"}
            attempts.append({**attempt, "seconds": elapsed(attempt_started)})
            report["error"] = attempt["detail"] if attempt["exit_code"] != 0 else "New session was not listed"
            if attempt["exit_code"] != 0 and index < retry:
                time.sleep(min(5, remaining()))
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        report["error"] = str(exc)

    return {**report, "seconds": elapsed(started)}


def run_vm(session, source, timeout):
    command = ["colab", "exec", "--session", session, "--timeout", str(timeout)]
    lines = []
    timed_out = False
    try:
        with subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, errors="replace", env=dict(os.environ, PYTHONUNBUFFERED="1"),
        ) as process:
            def enforce_deadline():
                nonlocal timed_out
                if process.poll() is None:
                    timed_out = True
                    process.kill()

            timer = Timer(timeout, enforce_deadline)
            timer.start()
            try:
                try:
                    with process.stdin:
                        process.stdin.write(source)
                except BrokenPipeError:
                    pass
                for line in process.stdout:
                    if line.endswith("\n"):
                        lines.append(line)
                        print_progress(line)
                process.wait()
            finally:
                timer.cancel()
                timer.join()
                if process.poll() is None:
                    process.kill()
    except OSError as exc:
        return "".join(lines), str(exc)
    output = "".join(lines)
    if timed_out:
        return output, f"Colab exec timed out after {timeout:g} s"
    error = None
    if process.returncode:
        diagnostics = "".join(line for line in lines if not line.startswith("@")).strip()
        error = diagnostics or f"Colab CLI exited with {process.returncode}"
    return output, error


def print_progress(line):
    if line.startswith("@stage_start "):
        phase = json.loads(line.removeprefix("@stage_start "))
        print(f"[{phase['index']}/{phase['total']}] {phase['name']} ...", flush=True)
    elif line.startswith("@stage "):
        phase = json.loads(line.removeprefix("@stage "))
        state = phase.get("state", "ok") if phase["status"] == "ok" else phase["status"]
        outcome = "done" if phase["status"] == "ok" else "failed"
        print(f"  -> {outcome} in {phase['seconds']:.3f} s ({state})", flush=True)


def deploy(args):
    started = time.perf_counter()
    print(
        f"Deploying {args.model} to {args.session} with n_ctx={args.context}, parallel={args.parallel}",
        flush=True,
    )
    source = (
        VM_SCRIPT.read_text(encoding="utf-8")
        + f"\ndeploy({args.context}, {args.restart}, {args.parallel}, {args.model!r})\n"
    )
    stages = {}
    vm_report = {}
    output = ""
    error = None
    for attempt in range(2):
        stages = {}
        vm_report = {}
        output, error = run_vm(args.session, source, args.deploy_timeout)
        for line in output.splitlines():
            if line.startswith("@stage "):
                stage = json.loads(line.removeprefix("@stage "))
                stages[stage.pop("name")] = stage
            elif line.startswith("@deployment "):
                vm_report = json.loads(line.removeprefix("@deployment "))
        error = vm_report.get("error") or error
        if not error or stages or attempt == 1 or "Connection was lost" not in error:
            break
        print("Colab exec connection lost before deployment started; retrying in 5 s...", flush=True)
        time.sleep(5)
    if not vm_report and not error:
        error = output.strip() or "Colab did not return a deployment report"
    return {**vm_report, "status": "failed" if error else "ok", "error": error,
            "session": args.session, "model_key": args.model, "context": args.context,
            "parallel": args.parallel, "stages": stages, "seconds": elapsed(started)}


def check_status(args):
    try:
        result = colab("status", "--session", args.session, timeout=30)
        print(result.stdout.strip())
        if result.returncode:
            return {"error": command_error(result)}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"error": str(exc)}

    output, error = run_vm(args.session, PROBE, 30)
    for line in output.splitlines():
        if line.startswith("@status "):
            health = json.loads(line.removeprefix("@status "))
            model_name = Path(health.get("model_path") or "").name or "unknown"
            print(
                f"health: {health['health']} | model: {model_name} | "
                f"n_ctx: {health['context']} | slots: {health.get('slots', 1)}"
            )
            return {**health, "error": error or (None if health["health"] == "ok" else "Health check failed")}
    return {"error": error or output.strip() or "Colab did not return a health check result"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gpu", type=str.upper, choices=("L4", "A100", "H100", "T4", "G4"), default="L4")
    parser.add_argument("--session", "-s", default="l4")
    parser.add_argument("--model", "-m", choices=("gemma4", "qwen"), default="gemma4",
                        help="Model preset to deploy (default: gemma4)")
    parser.add_argument("--status", action="store_true", help="Check session, health and context")
    parser.add_argument("--context", type=int, default=131_072)
    parser.add_argument("--parallel", type=int, default=1, help="Number of concurrent llama-server slots")
    parser.add_argument("--reuse", action="store_true", help="Allow reusing an already running session of the same name")
    parser.add_argument("--restart", action="store_true", help="Restart the managed llama-server")
    parser.add_argument("--retry", type=int, default=0, help="Additional allocation attempts")
    parser.add_argument("--timeout", type=float, default=120, help="GPU allocation deadline in seconds")
    parser.add_argument("--deploy-timeout", type=float, default=1800, help="Deployment deadline in seconds")
    parser.add_argument("--output", "-o", type=Path, help="Override the timing report path")
    args = parser.parse_args()
    if args.retry < 0 or min(args.timeout, args.context, args.deploy_timeout, args.parallel) <= 0:
        parser.error("--retry must be nonnegative and timeout, context, and parallel values must be positive")

    started_at = datetime.now(timezone.utc)
    started = time.perf_counter()
    if args.status:
        kind = "status"
        report = {"session": args.session, **check_status(args)}
        rows = []
    else:
        kind = "deploy"
        allocation = ensure_gpu(args.gpu, args.session, args.retry, args.timeout, allow_existing=args.reuse)
        deployment = deploy(args) if allocation["status"] == "ok" else None
        report = {"allocation": allocation, "deployment": deployment,
                  "error": (deployment or allocation)["error"]}
        rows = [("GPU allocation", allocation)]
        if deployment:
            rows.extend(deployment["stages"].items())
            rows.append(("Deployment wall time", deployment))

    report.update(started_at=started_at.isoformat(), total_seconds=elapsed(started),
                  status="failed" if report["error"] else "ok")
    stamp = started_at.strftime("%Y%m%dT%H%M%S%fZ")
    path = args.output or RUNS_DIR / f"{args.gpu.lower()}-{kind}-timing-{stamp}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if rows:
        print(f"{'Phase':<24} {'Seconds':>10}  State")
        for name, phase in rows:
            print(f"{name:<24} {phase['seconds']:>10.6f}  {phase.get('state', phase['status'])}")
    print(f"Total {report['total_seconds']:.3f} s ({report['status']})")
    if report["error"]:
        print(report["error"])
    print(f"Report {path}")
    return int(report["status"] != "ok")


if __name__ == "__main__":
    raise SystemExit(main())
