#!/usr/bin/env python3
"""Continuously retry Colab GPU allocation (e.g. A100/H100/L4) with backoff, lock, and optional auto-boot / Codex callback."""

import argparse
import fcntl
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from up import ensure_gpu

INFRA_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = INFRA_DIR.parent
UP_SCRIPT = INFRA_DIR / "up.py"


def log(message: str) -> None:
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S %Z')}] {message}", flush=True)


def run(args: list[str], timeout: int = 120, **kwargs):
    return subprocess.run(
        args,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=timeout,
        **kwargs,
    )


def wait_for_gpu(session: str, gpu: str, initial_delay: int, max_delay: int) -> int:
    attempts = 0
    delay = initial_delay
    while True:
        report = ensure_gpu(gpu, session, retry=0, timeout=120, allow_existing=True)
        attempts += len(report["attempts"])
        if report["status"] == "ok":
            log(f"Colab 已确认会话 {session} 分配到 {gpu}，共发起 {attempts} 次申请")
            return attempts
        log(f"{report['error']}，{delay} 秒后重试")
        time.sleep(delay)
        delay = min(delay * 2, max_delay)


def maybe_boot(session: str, gpu: str, context: int) -> None:
    log(f"开始在会话 {session} 自动拉起 llama-server (n_ctx={context})...")
    result = subprocess.run(
        [
            sys.executable,
            str(UP_SCRIPT),
            "--session",
            session,
            "--gpu",
            gpu,
            "--context",
            str(context),
            "--reuse",
        ],
        stdin=subprocess.DEVNULL,
    )
    if result.returncode == 0:
        log(f"llama-server 已在会话 {session} 就绪")
    else:
        log(f"llama-server 自动拉起失败（退出码 {result.returncode}），请手动检查")


def notify_codex(codex: str, thread_id: str, session: str, gpu: str, attempts: int) -> None:
    message = (
        f"Colab {gpu} 后台申请任务已完成。服务端已确认会话 {session} 拿到 {gpu}，"
        f"共发起 {attempts} 次申请。请告知用户结果并保留该 Colab 会话。"
    )
    while True:
        try:
            result = run([
                codex, "queue", "--thread", thread_id, "--message", message, "--resume",
            ])
        except subprocess.TimeoutExpired:
            log("Codex 回调超时，60 秒后重试回调")
        else:
            if result.returncode == 0:
                log("Codex 回调已入队，已请求恢复会话")
                return
            log(f"Codex 回调失败（退出码 {result.returncode}），60 秒后重试回调")
        time.sleep(60)


def main() -> int:
    parser = argparse.ArgumentParser(description="Continuously retry Colab GPU allocation.")
    parser.add_argument("--gpu", default="A100", help="Target GPU type (default: A100; e.g. A100, H100, L4)")
    parser.add_argument("--session", "-s", default=None, help="Colab session name (default: lowercase GPU name)")
    parser.add_argument("--initial-delay", type=int, default=60, help="Initial retry delay in seconds (default: 60)")
    parser.add_argument("--max-delay", type=int, default=300, help="Max retry delay in seconds (default: 300)")
    parser.add_argument("--boot", action="store_true", help="Automatically run up.py once allocated")
    parser.add_argument("--context", type=int, default=131_072, help="Context size when --boot is enabled")
    parser.add_argument(
        "--notify-thread",
        default=os.environ.get("CODEX_THREAD_ID"),
        help="Optional Codex thread ID to resume on success (defaults to CODEX_THREAD_ID env var)",
    )
    args = parser.parse_args()

    colab = shutil.which("colab")
    if not colab:
        raise SystemExit("PATH 中找不到 `colab` CLI")

    gpu = args.gpu.upper()
    session = args.session or gpu.lower()

    runs_dir = PROJECT_ROOT / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)
    lock_path = runs_dir / f".retry-{session}.lock"

    with lock_path.open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit(f"会话 {session} 的后台重试任务已在运行（锁文件：{lock_path}）")

        log(f"开始申请 Colab {gpu}（会话 {session}），PID {os.getpid()}")
        attempts = wait_for_gpu(session, gpu, args.initial_delay, args.max_delay)

        if args.boot:
            maybe_boot(session, gpu, args.context)

        if args.notify_thread:
            codex = shutil.which("codex")
            if codex:
                notify_codex(codex, args.notify_thread, session, gpu, attempts)
            else:
                log("未找到 `codex` CLI，跳过线程回调")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
