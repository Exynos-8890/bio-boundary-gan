"""Deploy and measure llama-server inside the Colab VM."""

from contextlib import contextmanager
import fcntl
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

ROOT = Path("/content/colab-llm")
HOST = "127.0.0.1"
PORT = "18080"
BASE_URL = f"http://{HOST}:{PORT}"
RELEASE = "b13111"
GH_HOST = "github.com"
HF_HOST = "huggingface.co"
DEFAULT_MODEL_KEY = "gemma4"
MODELS = {
    "gemma4": {
        "name": "gemma-4-31b-it-heretic-ara.i1-IQ4_XS.gguf",
        "alias": "gemma-4-31b-heretic",
        "repo": "mradermacher/gemma-4-31b-it-heretic-ara-i1-GGUF",
        "relpath": "gemma-4-31b-it-heretic-ara.i1-IQ4_XS.gguf",
    },
    "qwen": {
        "name": "Qwen3.8-27B-Uncensored-Q4_K_M.gguf",
        "alias": "qwen3.8-27b-uncensored",
        "repo": "electricpipelines/Qwen3.8-27B-Uncensored-GGUF",
        "relpath": "Q4_K_M/Qwen3.8-27B-Uncensored-Q4_K_M.gguf",
    },
}
STAGES = ("gpu_disk_check", "llama_cpp", "downloader_setup", "gguf_download",
          "server_ready", "smoke_inference")


def resolve_model(model_key):
    if model_key not in MODELS:
        raise ValueError(f"Unknown model key {model_key!r}; expected one of {tuple(MODELS)}")
    spec = MODELS[model_key]
    return {
        "key": model_key,
        "name": spec["name"],
        "alias": spec["alias"],
        "path": ROOT / spec["name"],
        "url": f"https://{HF_HOST}/{spec['repo']}/resolve/main/{spec['relpath']}",
    }


def emit(kind, data):
    print(f"@{kind} " + json.dumps(data), flush=True)


@contextmanager
def stage(name):
    emit("stage_start", {"name": name, "index": STAGES.index(name) + 1, "total": len(STAGES)})
    started = time.perf_counter()
    data = {"name": name, "status": "ok"}
    try:
        yield data
    except Exception as exc:
        data.update(status="failed", error=str(exc))
        raise
    finally:
        emit("stage", {**data, "seconds": round(time.perf_counter() - started, 6)})


def gpu_usage():
    output = subprocess.check_output([
        "nvidia-smi", "--query-gpu=name,memory.total,memory.used,driver_version",
        "--format=csv,noheader,nounits",
    ], text=True)
    return [
        {"name": name, "total_mib": int(total), "used_mib": int(used), "driver": driver}
        for name, total, used, driver in (line.split(", ") for line in output.splitlines())
    ]


def partial(path):
    return path.with_suffix(path.suffix + ".part")


def download(url, path):
    if path.exists():
        return {"state": "cached", "bytes": path.stat().st_size, "downloaded_bytes": 0,
                "download_seconds": 0, "mb_per_second": None}
    pending = partial(path)
    previous = pending.stat().st_size if pending.exists() else 0
    started = time.perf_counter()
    subprocess.run([
        "curl", "--fail", "--location", "--silent", "--show-error", "--retry", "3",
        "--continue-at", "-", "--output", str(pending), url,
    ], check=True)
    seconds = time.perf_counter() - started
    pending.replace(path)
    size = path.stat().st_size
    transferred = size - previous
    return {"state": "resumed" if previous else "cold", "bytes": size,
            "downloaded_bytes": transferred, "download_seconds": round(seconds, 6),
            "mb_per_second": round(transferred / 1_000_000 / seconds, 3)}


def setup_aria2(model, data):
    if model["path"].exists():
        data["state"] = "skipped"
        return False
    if shutil.which("aria2c"):
        data["state"] = "available"
        return True

    for args in (["apt-get", "update", "-qq"], ["apt-get", "install", "-y", "-qq", "aria2"]):
        try:
            result = subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
        except (OSError, subprocess.TimeoutExpired) as exc:
            data.update(state="fallback", reason=str(exc))
            return False
        if result.returncode:
            data.update(state="fallback", reason=f"{' '.join(args)} exited with {result.returncode}")
            return False

    available = shutil.which("aria2c") is not None
    data["state"] = "installed" if available else "fallback"
    return available


def download_model(model, use_aria2, data):
    model_path = model["path"]
    if use_aria2 and not model_path.exists():
        with tempfile.TemporaryDirectory(dir=ROOT) as temp:
            started = time.perf_counter()
            result = subprocess.run([
                "aria2c", "-x", "16", "-s", "16", "-k", "1M", "--file-allocation=none",
                "--max-tries=2", "--timeout=30", "--summary-interval=0", "--dir", temp,
                "--out", model["name"], model["url"],
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            seconds = time.perf_counter() - started
            if result.returncode == 0:
                pending = Path(temp) / model["name"]
                size = pending.stat().st_size
                pending.replace(model_path)
                data.update(state="cold", downloader="aria2c", requested_connections=16,
                            bytes=size, downloaded_bytes=size, download_seconds=round(seconds, 6),
                            mb_per_second=round(size / 1_000_000 / seconds, 3))
                return
            data.update(aria2_exit_code=result.returncode, aria2_seconds=round(seconds, 6))

    data.update(download(model["url"], model_path))
    data["downloader"] = None if data["state"] == "cached" else "curl"


def install_llama(data):
    binary_dir = ROOT / RELEASE
    if binary_dir.exists():
        data["state"] = "cached"
        return next(binary_dir.rglob("llama-server"))

    assets = []
    data["assets"] = assets
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        extracted = Path(temp) / RELEASE
        extracted.mkdir()
        for prefix in ("llama", "cudart-llama"):
            name = f"{prefix}-{RELEASE}-bin-ubuntu-cuda-12.8-x64.tar.gz"
            url = f"https://{GH_HOST}/ggml-org/llama.cpp/releases/download/{RELEASE}/{name}"
            archive = ROOT / name
            asset = {"file": name, **download(url, archive)}
            assets.append(asset)
            started = time.perf_counter()
            with tarfile.open(archive) as bundle:
                bundle.extractall(extracted, filter="data")
            asset["extract_seconds"] = round(time.perf_counter() - started, 6)
        server = next(extracted.rglob("llama-server")).relative_to(extracted)
        extracted.rename(binary_dir)

    states = {asset["state"] for asset in assets}
    data["state"] = states.pop() if len(states) == 1 else "mixed"
    if data["state"] == "cached":
        data["state"] = "cached_archives"
    return binary_dir / server


def request_json(path, payload=None, timeout=2):
    req = urllib.request.Request(
        BASE_URL + path,
        data=None if payload is None else json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.load(response)


def server_props():
    try:
        if request_json("/health").get("status") == "ok":
            return request_json("/props")
    except (urllib.error.URLError, TimeoutError):
        pass
    return None


def matches(props, model, context, parallel):
    n_ctx = props["default_generation_settings"]["n_ctx"]
    return (
        props.get("model_path") == str(model["path"])
        and props.get("total_slots", 1) == parallel
        and n_ctx in (context, context // parallel)
    )


def managed_pid():
    for cmdline in Path("/proc").glob("[0-9]*/cmdline"):
        try:
            args = os.fsdecode(cmdline.read_bytes()).rstrip("\0").split("\0")
        except (FileNotFoundError, PermissionError, ProcessLookupError):
            continue
        if (args
                and Path(args[0]).name == "llama-server"
                and args[0].startswith(f"{ROOT}/")
                and ["--port", PORT] == args[-2:]):
            return int(cmdline.parent.name)
    return None


def ensure_server(server, model, context, restart, parallel, data):
    props = server_props()
    if props is not None and matches(props, model, context, parallel) and not restart:
        data.update(
            state="reused",
            model=model["name"],
            alias=model["alias"],
            context=context,
            parallel=parallel,
            slot_context=props["default_generation_settings"]["n_ctx"],
        )
        return

    pid = managed_pid()
    if props is not None and (not restart or pid is None):
        raise RuntimeError("Existing service has a different configuration or is unmanaged. "
                           "Use --restart for a managed service.")
    if pid is not None:
        if not restart:
            raise RuntimeError("Managed llama-server is still running. Recheck readiness or use --restart.")
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        deadline = time.monotonic() + 20
        while managed_pid() == pid:
            if time.monotonic() >= deadline:
                raise TimeoutError("Managed llama-server did not stop")
            time.sleep(0.2)

    lib_dirs = {str(server.parent), *(str(path.parent) for path in (ROOT / RELEASE).rglob("*.so*"))}
    if os.environ.get("LD_LIBRARY_PATH"):
        lib_dirs.add(os.environ["LD_LIBRARY_PATH"])
    env = dict(os.environ, LD_LIBRARY_PATH=":".join(sorted(lib_dirs)))
    command = [
        str(server), "-m", str(model["path"]), "--alias", model["alias"],
        "-ngl", "999", "-c", str(context), "--parallel", str(parallel),
        "--flash-attn", "on", "--cache-type-k", "q4_0", "--cache-type-v", "q4_0",
        "--batch-size", "2048", "--ubatch-size", "512", "--no-context-shift",
        "--host", HOST, "--port", PORT,
    ]
    server_log = ROOT / "server.log"
    with server_log.open("w") as log:
        proc = subprocess.Popen(
            command, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
            env=env, start_new_session=True,
        )

    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(server_log.read_text(errors="replace")[-4000:])
        props = server_props()
        if props is not None:
            if not matches(props, model, context, parallel):
                raise RuntimeError("llama-server /props model_path, total_slots, or n_ctx mismatch")
            data.update(
                state="restarted" if pid else "started",
                model=model["name"],
                alias=model["alias"],
                context=context,
                parallel=parallel,
                slot_context=props["default_generation_settings"]["n_ctx"],
                pid=proc.pid,
            )
            return
        time.sleep(0.25)
    raise TimeoutError(f"llama-server did not become ready in 180 s. See {server_log}")


def smoke_test():
    started = time.perf_counter()
    result = request_json("/completion", {
        "prompt": "Continue the sequence of integers: 1, 2, 3, 4,",
        "n_predict": 16,
        "temperature": 0,
        "cache_prompt": False,
    }, timeout=60)
    seconds = time.perf_counter() - started
    timings = result["timings"]
    tokens = timings["predicted_n"]
    if tokens < 1 or not result["content"].strip():
        raise RuntimeError("Smoke test returned no generated text")
    return {"latency_seconds": round(seconds, 6), "generated_tokens": tokens,
            "tokens_per_second": timings["predicted_per_second"]}


def run_deployment(model, context, restart, parallel, report):
    with stage("gpu_disk_check") as data:
        data.update(gpus=gpu_usage(), disk_free_bytes=shutil.disk_usage(ROOT).free)
        if not model["path"].exists():
            pending = partial(model["path"])
            available = data["disk_free_bytes"] + (pending.stat().st_size if pending.exists() else 0)
            if available < 17_000_000_000:
                raise RuntimeError("GGUF needs at least 17 GB of VM disk space")

    with stage("llama_cpp") as data:
        server = install_llama(data)

    with stage("downloader_setup") as data:
        use_aria2 = setup_aria2(model, data)

    with stage("gguf_download") as data:
        download_model(model, use_aria2, data)

    with stage("server_ready") as data:
        ensure_server(server, model, context, restart, parallel, data)
    report["gpus_ready"] = gpu_usage()

    with stage("smoke_inference") as data:
        data.update(smoke_test())


def deploy(context, restart=False, parallel=1, model_key=DEFAULT_MODEL_KEY):
    started = time.perf_counter()
    model = resolve_model(model_key)
    report = {
        "release": RELEASE,
        "model_key": model["key"],
        "model": model["name"],
        "alias": model["alias"],
        "parallel": parallel,
        "error": None,
    }
    try:
        ROOT.mkdir(exist_ok=True)
        with (ROOT / ".deploy.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            run_deployment(model, context, restart, parallel, report)
    except Exception as exc:
        report["error"] = f"{type(exc).__name__}: {exc}"
    emit("deployment", {**report, "vm_seconds": round(time.perf_counter() - started, 6)})
