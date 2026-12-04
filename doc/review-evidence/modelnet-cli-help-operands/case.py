"""Exercise the standalone CLI against an isolated native ModelNet helper."""
import hashlib
import json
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
root = Path("/tmp/btx-model-argv")
model = root / "help"
model.mkdir(parents=True)
(model / "model.safetensors").write_bytes(struct.pack("<Q", 2) + b"{}")
endpoint = root / "store" / "modeld.sock"
missing = root / "unavailable.sock"
observations, checks = {}, {}

def call(method, params):
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
        sock.settimeout(4)
        sock.connect(str(endpoint))
        data = dict(jsonrpc="1.0", id=1, method=method, params=params)
        sock.sendall(json.dumps(data).encode() + b"\n")
        sock.shutdown(socket.SHUT_WR)
        with sock.makefile("rb") as response:
            reply = json.loads(response.readline())
    if reply.get("error"):
        raise RuntimeError(reply["error"])
    return reply["result"]

def run(name, *args, with_socket=True):
    argv = [sys.executable, str(client), "--json"]
    if with_socket:
        argv += ["--socket", str(endpoint)]
    p = subprocess.run([*argv, *args], cwd=root, capture_output=True, text=True, timeout=6)
    info = {"exit_code": p.returncode, "stderr": p.stderr}
    try:
        info["json"] = json.loads(p.stdout)
    except ValueError:
        # One line is enough to show whether the CLI returned a usage screen.
        info["first_stdout_line"] = next(iter(p.stdout.splitlines()), "")
    observations[name] = info
    return info

def is_usage(row):
    return row["exit_code"] == 0 and row.get("first_stdout_line", "").startswith("usage: btx-model")

def shows_model(row, model_id):
    return row["exit_code"] == 0 and row.get("json", {}).get("model_id") == model_id

def finds_model(row, model_id):
    return row["exit_code"] == 0 and any(
        x.get("model_id") == model_id for x in row.get("json", {}).get("results", [])
    )

with (results / "helper.log").open("wb") as log:
    helper = subprocess.Popen(
        [str(helper_binary), f"-modeldir={endpoint.parent}", "-modelstorage=auto",
         "-modelbind=127.0.0.1:29447", "-modelhost"],
        cwd=root, stdout=log, stderr=subprocess.STDOUT,
    )
    try:
        ready = time.monotonic() + 15
        while not endpoint.is_socket():
            if time.monotonic() >= ready or helper.poll() is not None:
                raise RuntimeError("standalone helper did not start")
            time.sleep(0.1)
        observations["identity"] = {
            "machine": platform.machine(),
            "os": Path("/etc/os-release").read_text(),
            "client_sha256": hashlib.sha256(client.read_bytes()).hexdigest(),
            "helper_sha256": hashlib.sha256(payload.read_bytes()).hexdigest(),
            "launcher_sha256": hashlib.sha256(helper_binary.read_bytes()).hexdigest(),
        }
        hosted = run("host", "host", str(model), '{"pin":false}')
        model_id = hosted.get("json", {}).get("model_id")
        if hosted["exit_code"] or not model_id:
            raise RuntimeError("fixture model was not hosted")
        observations["model_id"] = model_id
        added = run("ordinary_alias_add", "alias", model_id, "ordinary")
        shown = run("ordinary_show", "show", "ordinary")
        checks["ordinary_alias_readback"] = added["exit_code"] == 0 and shows_model(shown, model_id)
        found = run("ordinary_search", "search", "ordinary")
        checks["ordinary_search"] = finds_model(found, model_id)
        literal = run("literal_alias_add", "alias", model_id, "help")
        aliases = call("getmodelaliases", [model_id]).get("aliases", [])
        observations["aliases"] = aliases
        checks["literal_alias_saved"] = literal["exit_code"] == 0 and any(
            (x == "help") or (isinstance(x, dict) and x.get("alias") == "help") for x in aliases
        )
        checks["literal_alias_readback"] = shows_model(run("literal_show", "show", "help"), model_id)
        checks["literal_search"] = finds_model(run("literal_search", "search", "help"), model_id)
        checks["global_help"] = is_usage(run("global_help", "--socket", str(missing), "help", with_socket=False))
        checks["socket_help"] = is_usage(run("socket_help", str(missing), "help", with_socket=False))
        checks["explicit_help"] = is_usage(run("explicit_help", "--socket", str(missing), "search", "--help", with_socket=False))
    finally:
        helper.terminate()
        observations["helper_exit"] = helper.wait(timeout=5)
        (results / "result.json").write_text(json.dumps({"checks": checks, "observations": observations}, indent=2) + "\n")

for name, yes in checks.items():
    print(f"{'PASS' if yes else 'FAIL'} {name}", flush=True)
sys.exit(0 if checks and all(checks.values()) else 1)
