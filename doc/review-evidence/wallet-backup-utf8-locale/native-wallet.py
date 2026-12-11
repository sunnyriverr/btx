"""Exercise wallet backup and restore with disposable, unfunded regtest state."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time

root = Path(__file__).resolve().parent
retained = Path(sys.argv[1]).resolve()
wrapper = Path(sys.argv[2]).resolve()
metadata = json.loads((retained / "BINARY-INPUTS.json").read_text())
for directory, key in (("bin", "binary_sha256"), ("lib", "dependency_sha256")):
    for name, expected in metadata[key].items():
        assert hashlib.sha256((retained / directory / name).read_bytes()).hexdigest() == expected

result = dict(started_utc=datetime.now(timezone.utc).isoformat(), source=metadata["source"],
              native_sha256=metadata["binary_sha256"],
              wrapper_sha256=hashlib.sha256(wrapper.read_bytes()).hexdigest(), cases={})
with tempfile.TemporaryDirectory(dir=root) as tmp:
    work = Path(tmp)
    datadir = work / "node"
    datadir.mkdir()
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    opts = ["-regtest", f"-datadir={datadir}", f"-rpcport={port}"]
    env = dict(HOME=tmp, PATH="/usr/bin:/bin", LC_ALL="en_US.UTF-8",
               DYLD_LIBRARY_PATH=str(retained / "lib"))
    cli = retained / "bin/btx-cli"

    def call(method, *args, wallet=None, check=True):
        target = [f"-rpcwallet={wallet}"] if wallet is not None else []
        return subprocess.run([str(cli), *opts, *target, method, *args], env=env, cwd=work,
                              capture_output=True, encoding="utf-8", timeout=20, check=check)

    def rpc(*args, **kwargs):
        return json.loads(call(*args, **kwargs).stdout)

    def descriptors(name):
        return rpc("listdescriptors", "false", wallet=name)["descriptors"]

    flags = ["-listen=0", "-networkactive=0", "-listenonion=0", "-discover=0",
             "-dnsseed=0", "-fixedseeds=0", "-natpmp=0", "-swapnet=0",
             "-autoupdate=0", "-softwareexpiry=0", "-keypool=3",
             "-rpcbind=127.0.0.1", "-rpcallowip=127.0.0.1"]
    with (work / "daemon.log").open("w") as log:
        daemon = subprocess.Popen([str(retained / "bin/btxd"), *opts, *flags], cwd=work,
                                  env=env, stdout=log, stderr=log, start_new_session=True)
        try:
            for _ in range(100):
                assert daemon.poll() is None, "regtest daemon exited at startup"
                if call("getblockcount", check=False).returncode == 0:
                    break
                time.sleep(0.2)
            else:
                raise RuntimeError("regtest RPC did not become ready")
            assert rpc("getblockchaininfo")["chain"] == "regtest"
            assert rpc("getblockcount") == 0
            assert not rpc("getnetworkinfo")["networkactive"]
            for name in ("testing-wallet", "模型"):
                rpc("createwallet", name)
            originals = {name: descriptors(name) for name in rpc("listwallets")}
            assert all(originals.values())
            stdout = call("listwalletdir").stdout
            assert "模型" in stdout and "testing-wallet" in stdout
            rpc("unloadwallet", "模型")
            initial_wallets = rpc("listwallets")
            assert initial_wallets == ["testing-wallet"]
            for label, name, locale in (
                ("utf8-in-ascii", "模型", "C"),
                ("ascii-control", "testing-wallet", "C"),
                ("utf8-control", "模型", "en_US.UTF-8"),
            ):
                # listwalletdir always returns all names. Temporarily omit the Unicode
                # wallet for the pure ASCII producer control.
                wallet = datadir / "regtest/wallets/模型"
                parked = work / "temporary-original"
                if label == "ascii-control":
                    wallet.rename(parked)
                try:
                    output = work / label
                    run = subprocess.run(
                        [sys.executable, str(wrapper), "--cli", str(cli), "--datadir", str(datadir),
                         "--output-dir", str(output), "--cli-arg=-regtest",
                         f"--cli-arg=-rpcport={port}", f"--wallet={name}", "--skip-viewing-keys"],
                        cwd=work, env=env | {"LC_ALL": locale, "PYTHONUTF8": "0",
                                             "PYTHONCOERCECLOCALE": "0"},
                        capture_output=True, encoding="utf-8", timeout=90,
                    )
                finally:
                    if label == "ascii-control":
                        parked.rename(wallet)

                manifests = list(output.glob("*/manifest.json"))
                row = dict(exit=run.returncode, manifest=bool(manifests),
                           loaded_set_preserved=rpc("listwallets") == initial_wallets)
                result["cases"][label] = row
                assert row["loaded_set_preserved"]
                if run.returncode:
                    assert not manifests
                    row["error"] = run.stderr.strip().splitlines()[-1].replace(str(work), "<disposable>")
                    continue
                (manifest_path,) = manifests
                manifest = json.loads(manifest_path.read_bytes())
                assert manifest["wallets"] == [name]
                [entry] = manifest["exported_wallets"]
                assert entry["wallet"] == name and entry["integrity_ok"]
                assert f"manifest={manifest_path}" in run.stdout
                output_file = Path(entry["backup_file"])
                assert output in output_file.parents and output_file.is_file()
                restored = f"restored-{label}"
                rpc("restorewallet", restored, str(output_file))
                row["same_public_descriptors"] = descriptors(restored) == originals[name]
                assert row["same_public_descriptors"]
                rpc("unloadwallet", restored)
                assert rpc("listwallets") == initial_wallets
        finally:
            if daemon.poll() is None:
                try:
                    call("stop", check=False)
                    daemon.wait(timeout=12)
                except (OSError, subprocess.TimeoutExpired):
                    daemon.terminate()
                    try:
                        daemon.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        daemon.kill()
                        daemon.wait(timeout=5)
result["clean_shutdown"] = daemon.returncode == 0
print(json.dumps(result, indent=2))
assert result["clean_shutdown"]
assert all(case["exit"] == 0 for case in result["cases"].values())
