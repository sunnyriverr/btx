"""Check the FastStart caller path with a disconnected, walletless native node."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

root = Path(__file__).resolve().parent
retained = root.parent / "mempool-datacarrier-restart-policy"
fixture = root.parents[1] / "session-1/daily-value-1201/joint/input.dat"
build = json.loads((retained / "BINARY-INPUTS.json").read_text())
script = Path(sys.argv[1]).resolve()
port = int(os.environ.get("BTX_TEST_RPC_PORT", "54381"))

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

for name, expected in build["binary_sha256"].items():
    assert digest(retained / "bin" / name) == expected
framework = retained / "Frameworks/Python.framework/Versions/3.12/Python"
assert digest(framework) == build["loader_dependency"]["sha256"]
assert digest(fixture) == "a81f9d9026f6656831367b3c85c1742fee1e4c4ce3b87157e428b4841f09f437"
daemon, cli = (retained / "bin" / name for name in ("btxd", "btx-cli"))

with tempfile.TemporaryDirectory(prefix="faststart-path-") as directory:
    work = Path(directory).resolve()
    datadir = work / "relative-node"
    datadir.mkdir()
    env = {**{k:v for k,v in os.environ.items() if not k.startswith("BTX_")},
           "HOME": str(work), "DYLD_FRAMEWORK_PATH": str(retained / "Frameworks")}
    rpc_port = f"-rpcport={port}"
    base_args = ["-regtest", f"-datadir={datadir}", rpc_port]
    node_args = [
        "-listen=0", "-networkactive=0", "-dnsseed=0", "-fixedseeds=0", "-listenonion=0",
        "-discover=0", "-natpmp=0", "-swapnet=0", "-modelnet=0", "-autoupdate=0",
        "-softwareexpiry=0", "-disablewallet=1", f"-loadblock={fixture}",
        "-regtestmatmulrequireproductpayload=0", "-regtestmatmulbindingheight=2147483647",
        "-regtestmatmulproductdigestheight=2147483647", "-regtestmatmulv4height=2147483647",
        "-rpcbind=127.0.0.1",
    ]
    log_path = work / "startup.log"
    def run(*argv, timeout=5):
        return subprocess.run(argv, cwd=work, env=env, capture_output=True, text=True, timeout=timeout)

    def rpc(*argv):
        return run(cli, *base_args, *argv)

    with log_path.open("w") as log:
        node = subprocess.Popen([daemon, *base_args, *node_args], cwd=work, env=env, stdout=log, stderr=log)
    try:
        for _ in range(110):
            if node.poll() is not None:
                raise RuntimeError("Isolated daemon exited: " + log_path.read_text()[-1800:].replace(str(work), "<temporary>"))
            if rpc("getblockcount").stdout.strip() == "2":
                break
            time.sleep(0.2)
        else:
            raise RuntimeError("Isolated node did not reach fixture height")
        assert json.loads(rpc("getnetworkinfo").stdout)["networkactive"] is False
        tip = rpc("getbestblockhash").stdout.strip()
        origin = work / "origin-snapshot.dat"
        output = rpc("dumptxoutset", str(origin), "latest")
        output.check_returncode()
        assert json.loads(output.stdout)["base_hash"] == tip
        checksum = digest(origin)
        manifest = work / "manifest.json"
        manifest.write_text(json.dumps({"chain": "regtest", "height": 2, "blockhash": tip,
                                        "filename": origin.name, "sha256": checksum}))

        scenarios = {}
        for name, path in (("relative", datadir.name), ("absolute", str(datadir))):
            copied = datadir / "faststart" / origin.name
            copied.unlink(missing_ok=True)
            result = run(sys.executable, "-B", script, "service", "--chain=regtest",
                         f"--datadir={path}", f"--btx-cli={cli}", f"--snapshot-manifest={manifest}",
                         f"--cli-arg={rpc_port}", "--no-start-daemon", "--header-wait-secs=5",
                         "--poll-secs=0", timeout=12)
            if result.returncode:
                assert "RPC is not ready and --no-start-daemon was provided" in result.stderr, result.stderr
                diagnostic = run(cli, "-regtest", f"-datadir={path}", rpc_port,
                                 f"-conf={path}/faststart/faststart.conf", "getblockcount")
                native_message = diagnostic.stderr.strip().replace(str(work), "<temporary>")
                assert diagnostic.returncode and "faststart.conf" in native_message, native_message
            else:
                native_message = None
                assert "snapshot already superseded by active chainstate; skipping loadtxoutset" in result.stdout
                assert "chainstate bootstrap complete" in result.stdout
                assert digest(copied) == checksum
            assert (datadir / "faststart/faststart.conf").is_file()
            assert rpc("getbestblockhash").stdout.strip() == tip
            scenarios[name] = {
                "exit": result.returncode,
                "native_cli_error": native_message,
                "bootstrap_complete": "chainstate bootstrap complete" in result.stdout,
                "copied_snapshot_matches": copied.is_file() and digest(copied) == checksum,
                "tip_unchanged": True,
            }
        assert scenarios["absolute"]["bootstrap_complete"]
    finally:
        if node.poll() is None:
            try:
                rpc("stop").check_returncode()
                node.wait(timeout=10)
            finally:
                if node.poll() is None:
                    node.terminate()
                    node.wait(timeout=5)
    assert node.returncode == 0
    print(json.dumps({"binary_source": build["source"], "binary_sha256": build["binary_sha256"],
                      "script_sha256": digest(script), "snapshot_sha256": checksum, "tip": tip,
                      "cases": scenarios, "clean_shutdown": True}, indent=2))
    sys.exit(0 if scenarios["relative"]["bootstrap_complete"] else 1)
