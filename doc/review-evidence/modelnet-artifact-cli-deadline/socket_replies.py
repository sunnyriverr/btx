#!/usr/bin/env python3
"""Compare the real standalone ModelNet CLI against a delayed Unix socket.

Both versions get identical requests and a 63-second delay for the three
artifact replies. Read, card, and refusal controls respond immediately. No
real helper is started.
"""

import concurrent.futures
import hashlib
import json
from pathlib import Path
import runpy
import socketserver
import subprocess
import sys
import tempfile
import threading
import time


ROOT = Path(__file__).resolve().parent
MODEL_ID = "12" * 48
ARTIFACT_ID = "34" * 48
DELAY_S = 63
CLI = "contrib/modelnet/btx-model"


class ReplyHandler(socketserver.StreamRequestHandler):
    timeout = 5

    def handle(self):
        request = json.loads(self.rfile.readline())
        self.server.request = request
        time.sleep(self.server.delay)
        reply = {"id": request["id"], "error": self.server.error, "result": self.server.result}
        try:
            self.wfile.write((json.dumps(reply) + "\n").encode())
        except BrokenPipeError:
            self.server.client_closed = True


def run_case(root, stage, name, argv, method, params, result, delay=0, error=None):
    fixture_dir = root / (stage + "-" + name)
    fixture_dir.mkdir()
    socket = fixture_dir / "rpc.sock"
    if name == "card":
        card = fixture_dir / "local.btx"
        card.write_text(json.dumps({"uri": argv[1]}), encoding="utf-8")
        argv = ("host", "local.btx")
        params = [str(card.resolve()), "FREE_ONLY"]
    with socketserver.UnixStreamServer(str(socket), ReplyHandler) as server:
        server.request = None
        server.delay = delay
        server.result = result
        server.error = error
        server.client_closed = False
        worker = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
        worker.start()
        try:
            since = time.monotonic()
            proc = subprocess.run(
                [sys.executable, str(ROOT / stage / CLI), "--json", "--socket", str(socket), *argv],
                cwd=fixture_dir, capture_output=True, text=True, timeout=80, check=False,
            )
            elapsed = time.monotonic() - since
        finally:
            server.shutdown()
            worker.join()
        request = server.request
        assert request is not None and (request["method"], request["params"]) == (method, params), request
        received = json.loads(proc.stdout) if proc.stdout else {}
        if error:
            assert proc.returncode == 1 and error["message"] in received["error"], received
        elif delay and stage == "stock":
            assert proc.returncode == 1, received
            if received:
                assert received["error"] == f"{method}: timeout after 60.0s", received
            else:
                # Python 3.9's socket.timeout is distinct from TimeoutError.
                last_line = proc.stderr.splitlines()[-1]
                assert last_line == "socket.timeout: timed out", proc.stderr
                received = {"error": last_line, "traceback": True}
            assert 59 <= elapsed < delay and server.client_closed, (elapsed, server.client_closed)
        else:
            assert proc.returncode == 0, (proc.stderr, received)
            assert all(received.get(key) == val for key, val in result.items()), received
            if delay:
                assert elapsed >= delay, elapsed
        return {
            "case": name, "seconds": round(elapsed, 2), "configured_delay": delay,
            "returncode": proc.returncode, "rpc": method, "reply": received,
        }


def main():
    for stage in ("stock", "candidate"):
        cli = ROOT / stage / CLI
        print("main_cli_sha256", stage, hashlib.sha256(cli.read_bytes()).hexdigest())
    uri = runpy.run_path(str(ROOT / "stock" / CLI))["MODEL_URI_EXAMPLE"]
    cases = (
        ("host", ("host", "/tmp/model.safetensors", '{"publish":false,"pin":false}'), "hostmodel",
         ["/tmp/model.safetensors", {"publish": False, "pin": False}],
         {"imported": True, "model_id": MODEL_ID, "automatic_spend_atoms": 0}, DELAY_S),
        ("path", ("path", MODEL_ID), "exportmodelpath", [MODEL_ID],
         {"materialized": True, "artifact_id": ARTIFACT_ID, "path": "/fixture/checkout", "automatic_spend_atoms": 0}, DELAY_S),
        ("watch", ("watch-scan", "/tmp/watched-models"), "scanmodelwatch", ["/tmp/watched-models"],
         {"scanned": 1, "imported": 1, "automatic_spend_atoms": 0}, DELAY_S),
        ("read", ("transfers",), "getmodeltransfers", [],
         {"downloads": [], "automatic_spend_atoms": 0}),
        ("card", ("host", uri), "getmodel", [],
         {"model_id": MODEL_ID, "automatic_spend_atoms": 0}),
        ("refusal", ("host", "/tmp/model-refused.safetensors"), "hostmodel",
         ["/tmp/model-refused.safetensors", {"publish": True, "pin": True}],
         None, 0, {"code": "IO", "message": "fixture refusal"}),
    )
    # Use a short base path on macOS to stay within the Unix socket path limit.
    with tempfile.TemporaryDirectory(prefix="btx-deadline-", dir="/tmp") as tmp:
        with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
            tasks = [
                (stage, pool.submit(run_case, Path(tmp), stage, *case))
                for stage in ("stock", "candidate") for case in cases
            ]
            failures = []
            for stage, task in tasks:
                try:
                    print(stage, json.dumps(task.result(), sort_keys=True))
                except (AssertionError, ValueError, subprocess.SubprocessError) as exc:
                    failures.append(exc)
                    print(stage, "observation failed", repr(exc), file=sys.stderr)
            if failures:
                raise SystemExit(1)


if __name__ == "__main__":
    main()
