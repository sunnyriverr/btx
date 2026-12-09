"""Exercise the documented backup wrapper and restore RPCs with disposable wallets."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
import socket
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import time

parser = argparse.ArgumentParser()
parser.add_argument("retained", type=Path)
parser.add_argument("variant", choices=("stock", "candidate"))
args = parser.parse_args()
root = Path(__file__).resolve().parent
retained = args.retained.resolve()
build = json.loads((retained / "BINARY-INPUTS.json").read_text())
wrapper = root / "wallet" / args.variant / "scripts/wallet_secure_backup.py"


def digest(path):
    with path.open("rb") as stream:
        sha256 = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            sha256.update(chunk)
        return sha256.hexdigest()


for name, expected in build["binary_sha256"].items():
    assert digest(retained / "bin" / name) == expected, name
for name, expected in build["dependency_sha256"].items():
    assert digest(retained / "lib" / name) == expected, name
result = {"started_utc": datetime.now(timezone.utc).isoformat(), "node_source": build["source"],
          "node_binary_sha256": build["binary_sha256"], "dependency_sha256": build["dependency_sha256"],
          "platform": os.uname().machine, "wrapper_sha256": digest(wrapper), "cases": {}}
with tempfile.TemporaryDirectory(prefix=".native-", dir=root) as dirname:
    work = Path(dirname)
    datadir = work / "node"
    datadir.mkdir()
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    env = {"HOME": str(work), "PATH": "/opt/homebrew/bin:/usr/bin:/bin", "LC_ALL": "C",
           "DYLD_LIBRARY_PATH": str(retained / "lib")}
    options = ["-regtest", f"-datadir={datadir}", f"-rpcport={port}"]
    isolation = ["-listen=0", "-networkactive=0", "-listenonion=0", "-discover=0",
                 "-dnsseed=0", "-fixedseeds=0", "-natpmp=0", "-swapnet=0",
                 "-autoupdate=0", "-softwareexpiry=0", "-keypool=3",
                 "-rpcbind=127.0.0.1", "-rpcallowip=127.0.0.1"]
    cli = retained / "bin/btx-cli"
    archive_input = "Test-only disposable backup passphrase\n"

    def call(*command, wallet=None, input_text=None, extra=(), check=True):
        selector = [] if wallet is None else [f"-rpcwallet={wallet}"]
        run = subprocess.run([str(cli), *options, *selector, *extra, *command], cwd=work,
                             env=env, input=input_text, text=True, capture_output=True, timeout=20)
        if check and run.returncode:
            raise RuntimeError(f"{command[0]}: {run.stderr.strip().replace(str(work), '<disposable>')}")
        return run

    def rpc(*command, **kwargs):
        return json.loads(call(*command, **kwargs).stdout)

    def descriptors(wallet):
        return rpc("listdescriptors", "false", wallet=wallet)["descriptors"]

    with (work / "start.log").open("w") as log:
        daemon = subprocess.Popen([str(retained / "bin/btxd"), *options, *isolation],
                                  cwd=work, env=env, stdout=log, stderr=log, start_new_session=True)
        try:
            for _ in range(100):
                if daemon.poll() is not None:
                    tail = (work / "start.log").read_text().splitlines()[-8:]
                    detail = "\n".join(tail).replace(str(work), "<disposable>")
                    raise RuntimeError(f"Disposable regtest exited {daemon.returncode} at startup:\n{detail}")
                if not call("getblockcount", check=False).returncode:
                    break
                time.sleep(0.2)
            else:
                raise RuntimeError("Disposable regtest RPC did not start")
            assert rpc("getblockchaininfo")["chain"] == "regtest"
            assert not rpc("getnetworkinfo")["networkactive"]
            assert rpc("getblockcount") == 0
            wallets = datadir / "regtest/wallets"
            for name in ("team", "team/cold"):
                rpc("createwallet", name)
            originals = {name: descriptors(name) for name in ("team", "team/cold")}
            assert all(originals.values())
            assert originals["team"] != originals["team/cold"]
            assert {entry["name"] for entry in rpc("listwalletdir")["wallets"]} == set(originals)
            result["scanner_lists_both_wallets"] = True
            for case, selected, encrypted in (
                ("child_first", ("team/cold", "team"), False),
                ("parent_first", ("team", "team/cold"), False),
                ("single_child", ("team/cold",), False),
                ("encrypted_child_first", ("team/cold", "team"), True),
            ):
                loaded = set(rpc("listwallets"))
                output = work / case
                output.mkdir()
                command = [sys.executable, str(wrapper), "--cli", str(cli), "--datadir",
                           str(datadir), "--output-dir", str(output), "--cli-arg=-regtest",
                           f"--cli-arg=-rpcport={port}"]
                if encrypted:
                    command.append("--encrypt-output")
                command.extend(f"--wallet={name}" for name in selected)
                run = subprocess.run(command, cwd=work, env=env, text=True, capture_output=True,
                                     start_new_session=True, input=archive_input * 2 if encrypted else "",
                                     timeout=90)
                manifests = list(output.glob("*/manifest.json"))
                counts = {"exit": run.returncode, "manifest_present": bool(manifests),
                          "loaded_set_restored": set(rpc("listwallets")) == loaded, "restored": []}
                result["cases"][case] = counts
                assert counts["loaded_set_restored"]
                if run.returncode:
                    counts["first_wallet_written"] = any(output.glob("*/team/cold/cold.backup.dat"))
                    counts["second_wallet_written"] = any(output.glob("*/team/team.backup.dat"))
                    counts["error"] = run.stderr.strip().splitlines()[-1].replace(str(work), "<disposable>")
                    continue
                (manifest_path,) = manifests
                manifest = json.loads(manifest_path.read_text())
                assert manifest["wallets"] == list(selected)
                assert set(manifest["initially_loaded_wallets"]) == loaded
                assert set(manifest["final_loaded_wallets"]) == loaded
                entries = {entry["wallet"]: entry for entry in manifest["exported_wallets"]}
                assert set(entries) == set(selected)
                for index, (name, data) in enumerate(entries.items()):
                    assert data["integrity_ok"]
                    restored = f"restored-{case}-{index}"
                    path = Path(data["archive_file" if encrypted else "backup_file"])
                    assert output in path.parents and path.is_file()
                    if encrypted:
                        assert digest(path) == data["archive_sha256"]
                        rpc("restorewalletbundlearchive", restored, str(path), input_text=archive_input,
                            extra=["-stdinbundlepassphrase"])
                    else:
                        assert path.parent.relative_to(manifest_path.parent) == Path(name)
                        rpc("restorewallet", restored, str(path))
                    assert descriptors(restored) == originals[name], f"{case} restored a different wallet"
                    rpc("unloadwallet", restored)
                    shutil.rmtree(wallets / restored)
                    counts["restored"].append(name)
                assert set(rpc("listwallets")) == loaded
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
expected_failures = {"child_first"} if args.variant == "stock" else set()
assert {name for name, case in result["cases"].items() if case["exit"]} == expected_failures
