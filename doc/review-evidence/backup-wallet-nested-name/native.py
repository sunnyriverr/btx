"""Run the release backup wrapper with an isolated, retained regtest node."""

import hashlib
import json
import shlex
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

root = Path(__file__).resolve().parent
retained = Path(sys.argv[1]).resolve()
wrapper = root / "source/contrib/mining/backup-wallet.sh"
receipt = json.loads((retained / "BINARY-INPUTS.json").read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


for binary, sha256 in receipt["binary_sha256"].items():
    assert digest(retained / "bin" / binary) == sha256
python_dependency = retained / "Frameworks/Python.framework/Versions/3.12/Python"
assert digest(python_dependency) == receipt["loader_dependency"]["sha256"]

with tempfile.TemporaryDirectory(prefix=".native-", dir=root) as dirname:
    work = Path(dirname)
    datadir = work / "node"
    datadir.mkdir()
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    isolation = ["-listen=0", "-networkactive=0", "-listenonion=0", "-discover=0",
                 "-dnsseed=0", "-fixedseeds=0", "-natpmp=0", "-swapnet=0", "-modelnet=0",
                 "-autoupdate=0", "-softwareexpiry=0", "-keypool=3",
                 "-rpcbind=127.0.0.1", "-rpcallowip=127.0.0.1"]
    env = {"HOME": str(work), "PATH": "/usr/bin:/bin", "LC_ALL": "C",
           "DYLD_FRAMEWORK_PATH": str(retained / "Frameworks")}
    options = ["-regtest", f"-datadir={datadir}", f"-rpcport={port}"]
    cli = [str(retained / "bin/btx-cli"), *options]
    driver = work / "isolated-cli"
    driver.write_text("#!/bin/sh\nexec " + shlex.join(cli) + ' "$@"\n')
    driver.chmod(0o700)

    def call(*args, wallet=None, check=True):
        wallet_option = [] if wallet is None else [f"-rpcwallet={wallet}"]
        return subprocess.run([*cli, *wallet_option, *args], cwd=work, env=env, text=True,
                              capture_output=True, timeout=15, check=check)

    def rpc(*args, wallet=None):
        return json.loads(call(*args, wallet=wallet).stdout)

    result = {"node_source": receipt["source"], "binary_sha256": receipt["binary_sha256"],
              "wrapper_sha256": digest(wrapper), "cases": {}}
    with (work / "start.log").open("w") as log:
        with subprocess.Popen([str(retained / "bin/btxd"), *options, *isolation], cwd=work,
                              env=env, stdout=log, stderr=log) as daemon:
            try:
                for attempt in range(100):
                    if daemon.poll() is not None:
                        raise RuntimeError(f"Disposable node exited {daemon.returncode} during startup")
                    if call("getblockcount", check=False).returncode == 0:
                        break
                    time.sleep(0.2)
                else:
                    raise RuntimeError("Disposable regtest RPC did not start")
                assert rpc("getblockchaininfo")["chain"] == "regtest"
                assert not rpc("getnetworkinfo")["networkactive"]
                assert rpc("getblockcount") == 0
                for label, wallet in (("nested", "teams/miner one"), ("flat", "miner one")):
                    rpc("createwallet", wallet)
                    original = rpc("listdescriptors", "false", wallet=wallet)["descriptors"]
                    assert original
                    for fmt in ("bundle", "legacy"):
                        name = f"{label}-{fmt}"
                        output = work / name / "backups"
                        run = subprocess.run(["/bin/bash", str(wrapper), f"--cli={driver}",
                                              f"--wallet={wallet}", f"--backup-dir={output}",
                                              f"--format={fmt}"], cwd=work, env=env,
                                             capture_output=True, text=True, timeout=30, check=False)
                        case = {"exit": run.returncode, "restored_descriptors_match": False}
                        result["cases"][name] = case
                        if run.returncode != 0:
                            case["error"] = run.stderr.strip().replace(str(work), "<disposable>")
                            case["empty_destination"] = output.is_dir() and not any(output.iterdir())
                            continue
                        fields = dict(line.split("=", 1) for line in run.stdout.splitlines())
                        if fmt == "bundle":
                            index = Path(fields["bundle_result"])
                            backup = Path(json.loads(index.read_text())["backup_file"])
                            assert index.parent == output
                            assert Path(fields["bundle_dir"]).parent == output
                        else:
                            backup = Path(fields["wallet_backup"])
                            index = Path(fields["checksum"])
                            assert index.parent == output
                            assert index.read_text().split()[0] == digest(backup)
                        assert backup.is_file() and output in backup.parents
                        restored = f"restored-{name}"
                        rpc("restorewallet", restored, str(backup))
                        assert rpc("listdescriptors", "false", wallet=restored)["descriptors"] == original
                        rpc("unloadwallet", restored)
                        case["restored_descriptors_match"] = True
            finally:
                if daemon.poll() is None:
                    try:
                        call("stop", check=False)
                        daemon.wait(timeout=12)
                    except (subprocess.TimeoutExpired, OSError):
                        daemon.terminate()
                        try:
                            daemon.wait(timeout=5)
                        except subprocess.TimeoutExpired:
                            daemon.kill()
                            daemon.wait(timeout=5)
    result["clean_shutdown"] = daemon.returncode == 0
    print(json.dumps(result, indent=2))
    assert result["clean_shutdown"]
