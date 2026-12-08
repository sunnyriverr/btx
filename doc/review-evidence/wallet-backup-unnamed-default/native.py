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
wrapper = root / "unnamed" / args.variant / "scripts/wallet_secure_backup.py"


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
            rpc("createwallet", "top-level-seed")
            rpc("unloadwallet", "top-level-seed")
            wallets = datadir / "regtest/wallets"
            (wallets / "top-level-seed/wallet.dat").rename(wallets / "wallet.dat")
            (wallets / "top-level-seed").rmdir()
            rpc("loadwallet", "")
            rpc("createwallet", "teams/control wallet")
            originals = {name: descriptors(name) for name in ("", "teams/control wallet")}
            assert all(originals.values())
            assert originals[""] != originals["teams/control wallet"]
            assert rpc("getwalletinfo", wallet="")["walletname"] == ""
            assert {entry["name"] for entry in rpc("listwalletdir")["wallets"]} == set(originals)
            result["explicit_unnamed_rpc_with_named_loaded"] = True

            for case, selected, encrypted in (
                ("ordinary_directory", None, False), ("encrypted_archive", None, True),
                ("named_directory", "teams/control wallet", False),
                ("named_archive", "teams/control wallet", True),
                ("temporarily_load_unnamed", "", False),
            ):
                if case == "temporarily_load_unnamed":
                    rpc("unloadwallet", "")
                loaded = set(rpc("listwallets"))
                output = work / case
                output.mkdir()
                command = [sys.executable, str(wrapper), "--cli", str(cli), "--datadir",
                           str(datadir), "--output-dir", str(output), "--cli-arg=-regtest",
                           f"--cli-arg=-rpcport={port}", "--skip-viewing-keys"]
                if encrypted:
                    command.append("--encrypt-output")
                if selected is not None:
                    command.append(f"--wallet={selected}")
                run = subprocess.run(command, cwd=work, env=env, text=True, capture_output=True,
                                     start_new_session=True, input=archive_input * 2 if encrypted else "",
                                     timeout=90)
                counts = {"exit": run.returncode, "original_loaded_set_preserved": set(rpc("listwallets")) == loaded,
                          "restored": []}
                result["cases"][case] = counts
                assert counts["original_loaded_set_preserved"]
                if run.returncode:
                    counts["error"] = run.stderr.strip().splitlines()[-1].replace(str(work), "<disposable>")
                    continue
                (manifest_path,) = output.glob("*/manifest.json")
                manifest = json.loads(manifest_path.read_text())
                expected_wallets = set(originals) if selected is None else {selected}
                assert set(manifest["wallets"]) == expected_wallets
                assert set(manifest["initially_loaded_wallets"]) == loaded
                assert set(manifest["final_loaded_wallets"]) == loaded
                assert set(manifest["loaded_by_script"]) == expected_wallets - loaded
                entries = {entry["wallet"]: entry for entry in manifest["exported_wallets"]}
                assert set(entries) == expected_wallets
                for index, (name, entry) in enumerate(entries.items()):
                    assert entry["integrity_ok"]
                    restored = f"restored-{case}-{index}"
                    path = Path(entry["archive_file" if encrypted else "backup_file"])
                    assert output in path.parents and path.is_file()
                    if encrypted:
                        if not name:
                            assert path.name == "wallet.dat.bundle.btx" and path.parent.name == "wallet.dat"
                        assert digest(path) == entry["archive_sha256"]
                        rpc("restorewalletbundlearchive", restored, str(path), input_text=archive_input,
                            extra=["-stdinbundlepassphrase"])
                    else:
                        if not name:
                            assert path.parent.name == "wallet.dat"
                        rpc("restorewallet", restored, str(path))
                    assert descriptors(restored) == originals[name], f"{case} restored a different wallet"
                    rpc("unloadwallet", restored)
                    # Unlisted restores must not influence any subsequent all-wallet backup.
                    shutil.rmtree(wallets / restored)
                    counts["restored"].append("unnamed" if not name else "named")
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
expected_failures = {"ordinary_directory", "encrypted_archive", "temporarily_load_unnamed"} if args.variant == "stock" else set()
assert {name for name, case in result["cases"].items() if case["exit"]} == expected_failures
