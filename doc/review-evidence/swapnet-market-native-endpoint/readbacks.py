import json
import os
from pathlib import Path
import subprocess
import sys
import time

PACKAGE = Path("/artifacts/btx-0.34.18/bin")
RESULTS = Path("/results/records")
DATADIRS = Path(sys.argv[1])
MODES = {"observe": 25912, "recovery": 25913}


def run(command, payload=None, *, timeout=12):
    return subprocess.run(
        command, input=payload, text=True, capture_output=True, timeout=timeout,
        check=False,
    )


def save(label, execution):
    record = dict(returncode=execution.returncode, stdout=execution.stdout, stderr=execution.stderr)
    (RESULTS / f"{label}.json").write_text(json.dumps(record, indent=2) + "\n")


def decoded(execution):
    assert execution.returncode == 0, execution.stderr
    return json.loads(execution.stdout)


def cli(datadir, port):
    return [str(PACKAGE / "btx-cli"), "-regtest", f"-datadir={datadir}",
            f"-rpcport={port}"]


def wrapper(file, command, datadir, port):
    return run([sys.executable, f"/payload/{file}", command, "--cli",
                str(PACKAGE / "btx-cli"), "--regtest", "--datadir", str(datadir),
                "--rpcport", str(port)])


def verify(mode, datadir, port, daemon):
    command = cli(datadir, port)
    expires = time.monotonic() + 55
    while time.monotonic() < expires:
        assert daemon.poll() is None, f"{mode} daemon exited before RPC"
        rpc = run([*command, "getblockchaininfo"], timeout=8)
        if rpc.returncode == 0:
            break
        time.sleep(0.5)
    save(f"{mode}-chain", rpc)
    chain = decoded(rpc)
    assert chain["chain"] == "regtest" and chain["blocks"] == 0, chain
    assert not (datadir / "btx.conf").exists()
    refused = wrapper("stock_wrapper.py", "status", datadir, port)
    save(f"{mode}-stock-parser", refused)
    assert refused.returncode == 2 and "unrecognized arguments: --rpcport" in refused.stderr

    readings = {}
    for action, method in (("status", "getswapreadiness"), ("offers", "listswappublicoffers")):
        direct = run([*command, "-stdin", method], "{}\n")
        through = wrapper("wrapper.py", action, datadir, port)
        save(f"{mode}-{action}-direct", direct)
        save(f"{mode}-{action}-wrapper", through)
        readings[action] = decoded(through)
        assert readings[action] == decoded(direct), (mode, action)

    status, offers = readings["status"], readings["offers"]
    assert status["participation"]["mode"] == mode, status
    assert status["participation"]["startup_recovery_lock"] is (mode == "recovery"), status
    assert status["participation"]["new_trades_enabled"] is False, status
    assert status["wallet_loaded"] is False, status
    assert status["automatic_spend_atoms"] == "0", status
    assert status["public_offer_count"] == 0 and status["peer_count"] == 0, status
    assert offers["offers"] == [] and offers["next_cursor"] is None, offers
    return {"rpcport": port, "chain": chain["chain"], "blocks": chain["blocks"],
            "wallet_loaded": status["wallet_loaded"], "mode": mode,
            "startup_recovery_lock": status["participation"]["startup_recovery_lock"],
            "public_offer_count": status["public_offer_count"],
            "automatic_spend_atoms": status["automatic_spend_atoms"],
            "equal_readbacks": sorted(readings), "stock_parser_exit": refused.returncode}


def shutdown(datadir, port, daemon):
    if daemon.poll() is not None:
        return daemon.returncode
    try:
        stopped = run([*cli(datadir, port), "stop"])
        save(f"{datadir.name}-stop", stopped)
        if stopped.returncode == 0:
            return daemon.wait(timeout=18)
    except subprocess.TimeoutExpired:
        pass
    daemon.terminate()
    try:
        daemon.wait(timeout=8)
    except subprocess.TimeoutExpired:
        daemon.kill()
        daemon.wait()
    return daemon.returncode


def main():
    env = {**os.environ, "HOME": str(DATADIRS)}
    daemons = {}
    outcomes = {}
    clean_exit = {}
    try:
        for mode, port in MODES.items():
            datadir = DATADIRS / mode
            datadir.mkdir()
            with (RESULTS / f"{mode}-daemon.log").open("wb") as log:
                daemon = subprocess.Popen(
                    [str(PACKAGE / "btxd"), "-regtest", f"-datadir={datadir}",
                     f"-rpcport={port}", "-rpcbind=127.0.0.1",
                     "-listen=0", "-connect=0", "-dnsseed=0", "-discover=0",
                     "-disablewallet=1", "-swapnet=1", f"-swapnetmode={mode}"],
                    stdout=log, stderr=subprocess.STDOUT, env=env,
                )
            daemons[mode] = (datadir, port, daemon)
        for mode, args in daemons.items():
            print(f"Verify packaged readbacks on {mode} node at 127.0.0.1:{args[1]}")
            outcomes[mode] = verify(mode, *args)
    finally:
        for mode, args in daemons.items():
            clean_exit[mode] = shutdown(*args)
        (RESULTS / "result.json").write_text(json.dumps(
            {"nodes": outcomes, "daemon_exit": clean_exit}, indent=2, sort_keys=True,
        ) + "\n")
    assert set(outcomes) == set(MODES) and clean_exit == dict.fromkeys(MODES, 0)
    print("Both packaged nodes matched the raw CLI on read-only status and offers and shut down cleanly")


if __name__ == "__main__":
    main()
