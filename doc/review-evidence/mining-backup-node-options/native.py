"""Run the real mining backup utility against one disposable node with a custom endpoint."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import time

parser = argparse.ArgumentParser()
parser.add_argument("retained", type=Path)
parser.add_argument("variant", choices=("stock", "candidate"))
args = parser.parse_args()
root = Path(__file__).resolve().parent
retained = args.retained.resolve()
build = json.loads((retained / "BINARY-INPUTS.json").read_text())
backup = root / "endpoint" / args.variant / "contrib/mining/backup-wallet.sh"


def digest(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


for name, expected in build["binary_sha256"].items():
    assert digest(retained / "bin" / name) == expected
for name, expected in build["dependency_sha256"].items():
    assert digest(retained / "lib" / name) == expected

result = {"started_utc": datetime.now(timezone.utc).isoformat(), "native_revision": build["source"],
          "platform": os.uname().machine, "binary_sha256": build["binary_sha256"],
          "dependency_sha256": build["dependency_sha256"], "backup_script_sha256": digest(backup), "cases": {}}
with tempfile.TemporaryDirectory(prefix=".native-", dir=root) as tmp:
    work = Path(tmp)
    data = work / "node"
    data.mkdir()
    config = work / "generated node.conf"
    with socket.socket() as live, socket.socket() as idle:
        live.bind(("127.0.0.1", 0))
        idle.bind(("127.0.0.1", 0))
        port = live.getsockname()[1]
        unused_port = idle.getsockname()[1]
    cookie = work / "private-rpc-cookie"
    config.write_text(f"[regtest]\nrpcport={unused_port}\nrpccookiefile={cookie}\n")
    env = {"HOME": str(work), "PATH": "/opt/homebrew/bin:/usr/bin:/bin:/sbin",
           "LC_ALL": "C", "DYLD_LIBRARY_PATH": str(retained / "lib")}
    address = (f"-datadir={data}", f"-conf={config}", "-chain=regtest", f"-rpcport={port}")
    cli = retained / "bin/btx-cli"
    daemon_path = retained / "bin/btxd"

    def call(*cmd, wallet=None, rpc_options=address, check=True):
        selector = [] if wallet is None else [f"-rpcwallet={wallet}"]
        r = subprocess.run([str(cli), *rpc_options, *selector, *cmd], env=env, cwd=work, text=True,
                           capture_output=True, timeout=12)
        if check and r.returncode:
            raise RuntimeError(f"{cmd[0]}: {r.stderr.strip().replace(str(work), '<disposable>')}")
        return r

    def rpc(*cmd, **kwargs):
        return json.loads(call(*cmd, **kwargs).stdout)

    isolation = ["-listen=0", "-networkactive=0", "-listenonion=0", "-discover=0",
                 "-dnsseed=0", "-fixedseeds=0", "-natpmp=0", "-swapnet=0", "-autoupdate=0",
                 "-softwareexpiry=0", "-keypool=3", "-rpcbind=127.0.0.1", "-rpcallowip=127.0.0.1"]
    with (work / "start.log").open("w") as log:
        daemon = subprocess.Popen([str(daemon_path), *address, *isolation], env=env, cwd=work,
                                  stdout=log, stderr=log, start_new_session=True)
        try:
            for _ in range(100):
                if daemon.poll() is not None:
                    raise RuntimeError(f"Disposable node exited before RPC ({daemon.returncode})")
                if call("getblockcount", check=False).returncode == 0:
                    break
                time.sleep(0.2)
            else:
                raise RuntimeError("Disposable regtest did not start")
            assert rpc("getblockchaininfo")["chain"] == "regtest"
            assert not rpc("getnetworkinfo")["networkactive"]
            assert rpc("getblockcount") == 0
            assert cookie.is_file()
            for option_index, label in enumerate(("conf", "chain", "rpcport"), start=1):
                omitted = address[:option_index] + address[option_index + 1:]
                assert call("getblockcount", rpc_options=omitted, check=False).returncode
                result[f"{label}_required_by_fixture"] = True

            wallet_name = "teams/miner one"
            rpc("createwallet", wallet_name)
            rpc("createwallet", "other")
            original = rpc("listdescriptors", "false", wallet=wallet_name)["descriptors"]
            other = rpc("listdescriptors", "false", wallet="other")["descriptors"]
            assert original and other and original != other
            loaded = sorted(rpc("listwallets"))
            for routing in ("custom", "default"):
                if routing == "default":
                    # The wrapper's original no-connection-options call uses the default btx.conf lookup.
                    (data / "btx.conf").write_text("regtest=1\n" + config.read_text().replace(
                        f"rpcport={unused_port}", f"rpcport={port}"))
                for fmt in ("bundle", "legacy"):
                    case = f"{routing}_{fmt}"
                    destination = work / case
                    cmd = ["/bin/bash", str(backup), f"--datadir={data}", f"--cli={cli}",
                           f"--wallet={wallet_name}", f"--backup-dir={destination}", f"--format={fmt}"]
                    if routing == "custom":
                        cmd.extend([f"--conf={config}", "--chain=regtest", f"--rpcport={port}"])
                    run = subprocess.run(cmd, env=env, cwd=work, text=True, capture_output=True, timeout=45)
                    outcome = {"exit": run.returncode, "original_loaded_wallets_unchanged": sorted(rpc("listwallets")) == loaded}
                    result["cases"][case] = outcome
                    assert outcome["original_loaded_wallets_unchanged"]
                    if run.returncode:
                        outcome["error"] = run.stderr.strip().replace(str(work), "<disposable>")
                        outcome["output_exists"] = destination.exists()
                        continue
                    fields = dict(line.split("=", 1) for line in run.stdout.splitlines())
                    if fmt == "bundle":
                        contract = json.loads(Path(fields["bundle_result"]).read_text())
                        wallet_file = Path(contract["backup_file"])
                    else:
                        wallet_file = Path(fields["wallet_backup"])
                        assert Path(fields["checksum"]).read_text().split()[0] == digest(wallet_file)
                        outcome["legacy_checksum_valid"] = True
                    assert destination in wallet_file.parents and wallet_file.is_file()
                    copy = f"restore-{case}"
                    rpc("restorewallet", copy, str(wallet_file))
                    assert rpc("listdescriptors", "false", wallet=copy)["descriptors"] == original
                    outcome["restored_intended_wallet"] = True
                    rpc("unloadwallet", copy)
                    assert sorted(rpc("listwallets")) == loaded
        finally:
            try:
                if daemon.poll() is None:
                    call("stop", check=False)
                    daemon.wait(timeout=12)
            finally:
                if daemon.poll() is None:
                    daemon.terminate()
                    try:
                        daemon.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        daemon.kill()
                        daemon.wait(timeout=5)

result["clean_shutdown"] = daemon.returncode == 0
print(json.dumps(result, indent=2))
assert result["clean_shutdown"]
expected_failures = {"custom_bundle", "custom_legacy"} if args.variant == "stock" else set()
assert {label for label, outcome in result["cases"].items() if outcome["exit"]} == expected_failures
