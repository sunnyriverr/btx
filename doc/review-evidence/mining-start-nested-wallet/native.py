"""Observe native payout-wallet setup with the supervising command replaced by an inert recorder."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time

parser = argparse.ArgumentParser()
parser.add_argument("retained", type=Path)
parser.add_argument("variant", choices=("stock", "candidate"))
args = parser.parse_args()
retained = args.retained.resolve()
here = Path(__file__).resolve().parent
build = json.loads((retained / "BINARY-INPUTS.json").read_text())
script = here / args.variant / "contrib/mining/start-live-mining.sh"


def digest(path):
    check = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            check.update(chunk)
    return check.hexdigest()


for name, sha in build["binary_sha256"].items():
    assert digest(retained / "bin" / name) == sha
for name, sha in build["dependency_sha256"].items():
    assert digest(retained / "lib" / name) == sha

result = {"platform": os.uname().machine, "node_revision": build["source"], "binary_sha256": build["binary_sha256"],
          "dependency_sha256": build["dependency_sha256"], "script_sha256": digest(script), "cases": {}}
with tempfile.TemporaryDirectory(prefix=".native-", dir=here) as folder:
    home = Path(folder)
    data = home / "node"
    data.mkdir()
    scripts = home / "scripts"
    scripts.mkdir()
    start = scripts / "start-live-mining.sh"
    shutil.copyfile(script, start)
    inert = scripts / "live-mining-loop.sh"
    inert.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$BTX_FIXTURE_HANDOFF"\n')
    inert.chmod(0o700)
    with socket.socket() as endpoint:
        endpoint.bind(("127.0.0.1", 0))
        port = endpoint.getsockname()[1]
    env = {"HOME": str(home), "PATH": "/usr/bin:/bin:/sbin",
           "LC_ALL": "C", "DYLD_LIBRARY_PATH": str(retained / "lib")}
    cli = retained / "bin/btx-cli"
    daemon = retained / "bin/btxd"
    endpoint_args = ["-regtest", f"-datadir={data}", f"-rpcport={port}"]
    offline = ["-listen=0", "-networkactive=0", "-listenonion=0", "-discover=0",
               "-dnsseed=0", "-fixedseeds=0", "-natpmp=0", "-swapnet=0", "-autoupdate=0",
               "-softwareexpiry=0", "-keypool=3", "-rpcbind=127.0.0.1", "-rpcallowip=127.0.0.1"]

    def call(*command, wallet=None, check=True):
        selector = [] if wallet is None else [f"-rpcwallet={wallet}"]
        p = subprocess.run([str(cli), *endpoint_args, *selector, *command], env=env, cwd=home,
                           capture_output=True, text=True, timeout=15)
        if check and p.returncode:
            raise RuntimeError(f"{command[0]} failed: {p.stderr.strip().replace(str(home), '<disposable>')}")
        return p

    def rpc(*command, **kwargs):
        return json.loads(call(*command, **kwargs).stdout)

    with (home / "start.log").open("w") as log:
        process = subprocess.Popen([str(daemon), *endpoint_args, *offline], env=env, cwd=home,
                                   stdout=log, stderr=log, start_new_session=True)
        try:
            for _retry in range(100):
                if process.poll() is not None:
                    raise RuntimeError(f"Regtest exited {process.returncode} before RPC startup")
                if not call("getblockcount", check=False).returncode:
                    break
                time.sleep(0.2)
            else:
                raise RuntimeError("Disposable regtest RPC not ready")
            assert rpc("getblockchaininfo")["chain"] == "regtest"
            assert not rpc("getnetworkinfo")["networkactive"]
            wallets = ("flat miner", "teams/miner", "others/miner", "preexisting/miner", "manual/miner")
            for name in wallets:
                rpc("createwallet", name)
            out = home / "results"
            out.mkdir()
            (out / "preexisting").mkdir()
            addresses = {}
            for label, wallet in zip(("flat", "nested_one", "nested_two", "preexisting", "explicit"), wallets):
                address_file = out / f"{wallet}-mining-address.txt"
                command = ["/bin/bash", str(start), "--foreground", f"--datadir={data}", "--chain=regtest",
                           f"--rpcport={port}", f"--cli={cli}", f"--daemon={daemon}", f"--wallet={wallet}",
                           f"--results-dir={out}"]
                chosen = label == "explicit"
                if chosen:
                    address_file = out / "my-chosen-address.txt"
                    command.append(f"--address-file={address_file}")
                marker = home / f"{label}-handoff.txt"
                scoped_env = dict(env, BTX_FIXTURE_HANDOFF=str(marker))
                run = subprocess.run(command, env=scoped_env, cwd=home, text=True, capture_output=True, timeout=20)
                outcome = {"exit": run.returncode, "supervisor_reached": marker.exists()}
                result["cases"][label] = outcome
                if run.returncode:
                    assert not marker.exists()
                    assert not address_file.exists()
                    outcome["error"] = run.stderr.strip().replace(str(home), "<disposable>")
                    continue
                address = address_file.read_text().strip()
                handoff = marker.read_text().splitlines()
                assert f"--wallet={wallet}" in handoff
                assert f"--address={address}" in handoff
                assert f"--address-file={address_file}" in handoff
                assert rpc("getaddressinfo", address, wallet=wallet)["ismine"]
                assert sum(rpc("getaddressinfo", address, wallet=other)["ismine"] for other in wallets) == 1
                addresses[wallet] = address
                outcome["wallet_owns_passed_address"] = True
                outcome["address_destination"] = str(address_file.relative_to(out))
                # Supply that exact saved payout file on restart, preserving the supported explicit route.
                retry = command if chosen else [*command, f"--address-file={address_file}"]
                again = subprocess.run(retry, env=scoped_env, cwd=home, text=True, capture_output=True, timeout=20)
                assert again.returncode == 0, again.stderr
                assert address_file.read_text().strip() == address
                assert f"--address={address}" in marker.read_text().splitlines()
                outcome["explicit_file_reused_on_restart"] = True
            assert len(addresses.values()) == len(set(addresses.values()))
        finally:
            if process.poll() is None:
                try:
                    call("stop", check=False)
                    process.wait(timeout=10)
                except (OSError, subprocess.TimeoutExpired):
                    process.terminate()
                    try:
                        process.wait(timeout=4)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait(timeout=4)
result["clean_shutdown"] = process.returncode == 0
print(json.dumps(result, indent=2))
assert result["clean_shutdown"]
expected = {"nested_one", "nested_two"} if args.variant == "stock" else set()
assert {k for k, v in result["cases"].items() if v["exit"]} == expected
