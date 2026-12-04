"""Exercise the CLI and an untouched standalone helper from separate directories."""
import hashlib
import json
import os
from pathlib import Path
import platform
import socket
import struct
import subprocess
import sys
import time

results = Path("/results")
helper_binary = Path("/artifacts/btx-0.34.18/bin/btx-modeld")
payload = Path("/artifacts/btx-0.34.18/libexec/btx-modeld.real")
client = Path("/quickstart/btx-model")
root = Path("/tmp/btx-model-paths")
client_dir = root / "operator"
helper_dir = root / "service"
client_dir.mkdir(parents=True)
helper_dir.mkdir()
store = helper_dir / "store"
endpoint = store / "modeld.sock"
content = struct.pack("<Q", 2) + b"{}"
model_dir = client_dir / "model inputs"
model_dir.mkdir()
model = model_dir / "model.safetensors"
model.write_bytes(content)
relative_input = "./model inputs"
(client_dir / "rejected.pt").write_bytes(b"ordinary invalid fixture")
expected_digest = hashlib.sha384(content).hexdigest()
observations = {}
checks = {}

def call(method, params):
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
        sock.settimeout(4)
        sock.connect(str(endpoint))
        req = dict(jsonrpc="1.0", id=1, method=method, params=params)
        sock.sendall(json.dumps(req).encode() + b"\n")
        sock.shutdown(socket.SHUT_WR)
        with sock.makefile("rb") as response:
            reply = json.loads(response.readline())
    if reply.get("error"):
        raise RuntimeError(reply["error"])
    return reply["result"]

def run(name, verb, *args):
    p = subprocess.run(
        [sys.executable, str(client), "--json", "--socket", str(endpoint), verb, *args],
        cwd=client_dir, capture_output=True, text=True, timeout=8,
    )
    info = dict(exit_code=p.returncode, stderr=p.stderr)
    try:
        info["json"] = json.loads(p.stdout)
    except ValueError:
        info["text"] = p.stdout
    observations[name] = info
    return info

def ok(row):
    return row["exit_code"] == 0 and isinstance(row.get("json"), dict)

def verify_files(name, result):
    if not ok(result) or not result["json"].get("model_id"):
        return False
    reply = run(name, "files", result["json"]["model_id"])
    if not ok(reply):
        return False
    files = reply["json"].get("files", [])
    return (
        len(files) == 1
        and files[0].get("size") == len(content)
        and files[0].get("sha384") == expected_digest
    )

with (results / "helper.log").open("wb") as log:
    helper = subprocess.Popen(
        [str(helper_binary), f"-modeldir={store}", "-modelstorage=auto",
         "-modelbind=127.0.0.1:29447", "-modelhost"],
        cwd=helper_dir, stdout=log, stderr=subprocess.STDOUT,
    )
    try:
        ready = time.monotonic() + 15
        while not endpoint.is_socket():
            if time.monotonic() >= ready or helper.poll() is not None:
                raise RuntimeError("standalone helper did not expose its disposable socket")
            time.sleep(0.1)
        observations["identity"] = {
            "machine": platform.machine(),
            "os": Path("/etc/os-release").read_text(),
            "client_sha256": hashlib.sha256(client.read_bytes()).hexdigest(),
            "launcher_sha256": hashlib.sha256(helper_binary.read_bytes()).hexdigest(),
            "helper_sha256": hashlib.sha256(payload.read_bytes()).hexdigest(),
            "guest_release": helper_binary.parent.parent.name,
            "caller_path": str(client_dir), "helper_path": str(helper_dir),
        }
        observations["catalog_before"] = call("listmodels", [])
        preview = run("relative_preview", "preview", relative_input)
        checks["caller_relative_preview"] = ok(preview) and preview["json"].get("bytes") == len(content)
        absolute = run("absolute_preview", "preview", str(model_dir))
        checks["absolute_preview"] = ok(absolute) and absolute["json"].get("bytes") == len(content)
        observations["catalog_after_preview"] = call("listmodels", [])
        checks["preview_is_read_only"] = (
            observations["catalog_before"].get("models") == []
            and observations["catalog_after_preview"].get("models") == []
        )
        opts = '{"pin":false,"publish":false}'
        relative = run("relative_host", "host", relative_input, opts)
        checks["caller_relative_host_manifest"] = verify_files("relative_manifest", relative)
        absolute = run("absolute_host", "host", str(model_dir), opts)
        checks["absolute_host_manifest"] = verify_files("absolute_manifest", absolute)
        model_id = absolute.get("json", {}).get("model_id")
        if model_id:
            card = call("getmodelsharecard", [model_id])
            observations["share_card"] = card
            uri = card.get("uri") or (card.get("share") or {}).get("uri")
            if uri:
                (client_dir / "model.btx").write_text(uri + "\n")
                reply = run("relative_share_card", "host", "./model.btx")
                checks["caller_relative_share_card"] = (
                    ok(reply) and reply["json"].get("model_id") == model_id
                    and reply["json"].get("status") == "local"
                )
                reply = run("absolute_share_card", "host", str(client_dir / "model.btx"))
                checks["absolute_share_card"] = (
                    ok(reply) and reply["json"].get("model_id") == model_id
                    and reply["json"].get("status") == "local"
                )
        unsafe = run("unsupported_suffix", "host", "./rejected.pt")
        checks["unsupported_suffix"] = (
            unsafe["exit_code"] != 0 and "refusing .pt path" in json.dumps(unsafe)
        )
        checks.setdefault("caller_relative_share_card", False)
        checks.setdefault("absolute_share_card", False)
    finally:
        helper.terminate()
        observations["helper_exit"] = helper.wait(timeout=5)
        (results / "result.json").write_text(json.dumps({"checks": checks, "observations": observations}, indent=2) + "\n")

for name, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'} {name}", flush=True)
sys.exit(0 if checks and all(checks.values()) else 1)
