#!/usr/bin/env python3
"""Relay three OpenAI-compatible routes from loopback to a Colab llama-server."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import subprocess

HOST = "127.0.0.1"
PORT = 18080
SESSION = "l4"
PROXY_HEADER = "X-Colab-Session"
RELAY = """
import json
import urllib.error
import urllib.request

def relay(path, body, timeout):
    def frame(value):
        print("@relay " + json.dumps(value), flush=True)

    frame(None)
    request = urllib.request.Request("http://127.0.0.1:18080" + path, body,
                                     {"Content-Type": "application/json"})
    try:
        response = urllib.request.urlopen(request, timeout=timeout)
    except urllib.error.HTTPError as exc:
        response = exc
    with response:
        content_type = response.headers.get("Content-Type", "application/json")
        frame([response.status, content_type])
        if "text/event-stream" in content_type:
            for line in response:
                frame(line.decode("utf-8"))
        else:
            frame(response.read().decode("utf-8"))
"""


class ProxyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/health", "/v1/models"):
            self.send_error(404)
            return
        if self.local_request():
            self.relay()

    def do_POST(self):
        if self.path != "/v1/chat/completions":
            self.send_error(404)
            return
        if not self.local_request():
            return
        if self.headers.get_content_type() != "application/json":
            self.send_error(415)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size <= 0:
                raise ValueError
        except ValueError:
            self.send_error(400, "Expected a JSON request body")
            return
        self.relay(self.rfile.read(size))

    def local_request(self):
        port = self.server.server_port
        hosts = (f"{HOST}:{port}", f"localhost:{port}")
        if self.headers.get("Host") not in hosts or self.headers.get("Origin") not in (
            None, *(f"http://{host}" for host in hosts),
        ):
            self.send_error(403)
            return False
        return True

    def relay(self, body=None):
        timeout = 10 if body is None else 900
        source = RELAY + f"\nrelay({self.path!r}, {body!r}, {timeout})\n"
        command = ["colab", "exec", "-s", self.server.session, "--timeout", str(timeout + 5)]
        try:
            for _ in range(2):
                if self.forward(command, source):
                    return
        except (BrokenPipeError, ConnectionResetError):
            return
        except OSError as exc:
            self.log_error("Colab relay failed: %s", exc)
        self.send_error(502, "Colab did not return a response")

    def forward(self, command, source):
        with subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace",
        ) as bridge:
            try:
                try:
                    bridge.stdin.write(source)
                    bridge.stdin.close()
                except BrokenPipeError:
                    return False
                frames = (json.loads(line[7:]) for line in bridge.stdout if line.startswith("@relay "))
                missing = object()
                if next(frames, missing) is missing:
                    return False

                headers = next(frames, None)
                if headers is None:
                    self.send_error(502, "Colab started the request without returning an HTTP response")
                    return True

                status, content_type = headers
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header(PROXY_HEADER, self.server.session)
                self.end_headers()
                for frame in frames:
                    self.wfile.write(frame.encode("utf-8"))
                    self.wfile.flush()
                return True
            finally:
                if bridge.poll() is None:
                    bridge.terminate()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session", "-s", default=SESSION)
    parser.add_argument("--port", type=int, default=PORT)
    args = parser.parse_args()
    with ThreadingHTTPServer((HOST, args.port), ProxyHandler) as server:
        server.session = args.session
        print(f"Proxy listening on http://{HOST}:{args.port} for Colab {args.session}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
