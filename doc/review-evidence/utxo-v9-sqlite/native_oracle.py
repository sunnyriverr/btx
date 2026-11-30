"""Qualify a BTX converter against a disconnected, walletless, two-block test node."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import struct
import subprocess
import sys
import tempfile
import time

TIP = "a08b4ae9771643c2a431fe7960d0054cbfbe7e29b90b7dfc38de575bde9334de"
FIXTURE = "a81f9d9026f6656831367b3c85c1742fee1e4c4ce3b87157e428b4841f09f437"
DAEMON = "e762f614eaf2c3fe78f4bc88d593f88dfd754527d078056a2311e671c9b366ab"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def summarize(database, muhash_type):
    # The schema and row serialization follow tool_utxo_to_sqlite.py::calculate_muhash_from_sqlite_utxos.
    table_hash = muhash_type()
    rows = []
    with sqlite3.connect(database.as_uri() + "?mode=ro", uri=True) as con:
        for txid, n, value, coinbase, height, script in con.execute(
                "SELECT txid, vout, value, coinbase, height, scriptpubkey FROM utxos ORDER BY txid,vout"):
            spk = bytes.fromhex(script)
            # Only short output scripts occur on this deterministic chain.
            assert len(spk) < 253
            data = bytes.fromhex(txid)[::-1] + struct.pack("<IIqB", n, 2 * height + coinbase, value, len(spk))
            table_hash.insert(data + spk)
            rows.append([txid, n, value, coinbase, height, script])
    return {"rows": rows, "muhash": table_hash.digest()[::-1].hex()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("bin", "blocks", "stock", "candidate", "framework", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--python-runtime", type=Path)
    parser.add_argument("--port", type=int, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.framework))
    from test_framework.crypto.muhash import MuHash3072

    daemon = args.bin / "btxd"
    cli = args.bin / "btx-cli"
    assert digest(daemon) == DAEMON
    assert digest(args.blocks) == FIXTURE
    version = subprocess.check_output([cli, "-version"], text=True).splitlines()[0]
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        env = dict(os.environ, HOME=folder, LC_ALL="C")
        if args.python_runtime:
            env["DYLD_FRAMEWORK_PATH"] = str(args.python_runtime.resolve())
            env["DYLD_LIBRARY_PATH"] = str(args.python_runtime.resolve() / "Python.framework/Versions/3.12/lib")
        opts = ["-regtest", "-datadir=" + folder, f"-rpcport={args.port}"]
        profile = ["-regtestmatmulrequireproductpayload=0", "-regtestmatmulbindingheight=2147483647",
                   "-regtestmatmulproductdigestheight=2147483647", "-regtestmatmulv4height=2147483647"]
        flags = ["-server=1", "-rpcbind=127.0.0.1", "-listen=0", "-networkactive=0", "-dnsseed=0",
                 "-fixedseeds=0", "-listenonion=0", "-discover=0", "-natpmp=0", "-swapnet=0",
                 "-disablewallet=1", "-autoupdate=0", "-loadblock=" + str(args.blocks.resolve())]
        with (root / "startup.log").open("w") as startup:
            node = subprocess.Popen([daemon, *opts, *flags, *profile], env=env, stdout=startup, stderr=startup)
        def call(*commands, check=True):
            return subprocess.run([cli, *opts, *commands], env=env, text=True, capture_output=True,
                                  timeout=20, check=check)
        def rpc(*commands):
            return json.loads(call(*commands).stdout)
        def converter(source, snapshot, database, *switches):
            return [sys.executable, source, *switches, snapshot, database]
        try:
            for _ in range(120):
                if node.poll() is not None:
                    raise RuntimeError("Daemon exited before reaching tip: " +
                                       (root / "startup.log").read_text()[-1400:].replace(folder, "<tmp>"))
                if call("getbestblockhash", check=False).stdout.strip() == TIP:
                    break
                time.sleep(0.25)
            else:
                raise TimeoutError("Native node did not reach retained height-2 tip")
            stats = rpc("gettxoutsetinfo", "muhash")
            assert stats["height"] == 2 and stats["bestblock"] == TIP and stats["txouts"] > 0
            assert rpc("getnetworkinfo")["networkactive"] is False
            snap = root / "dump.dat"
            dumped = rpc("dumptxoutset", str(snap), "latest")
            assert dumped["base_hash"] == TIP and dumped["coins_written"] == stats["txouts"]
            assert snap.read_bytes()[:7] == b"utxo\xff\x09\x00"
            base = subprocess.run(converter(args.stock, snap, root / "stock.sqlite"), capture_output=True,
                                  timeout=20, text=True)
            assert base.returncode == 1 and "unknown UTXO dump version 9" in base.stdout, base.stdout
            file_db = root / "file.sqlite"
            run = subprocess.run(converter(args.candidate, snap, file_db, "--transparent-only"), capture_output=True,
                                 timeout=20, text=True)
            assert run.returncode == 0, (run.stdout + run.stderr).replace(folder, "<tmp>")
            result = summarize(file_db, MuHash3072)
            assert len(result["rows"]) == stats["txouts"] and result["muhash"] == stats["muhash"]
            fifo = root / "snapshot.fifo"
            os.mkfifo(fifo)
            stream_db = root / "stream.sqlite"
            child = subprocess.Popen(converter(args.candidate, fifo, stream_db, "--transparent-only"),
                                     text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                streamed = rpc("dumptxoutset", str(fifo), "latest")
                out, err = child.communicate(timeout=20)
                assert child.returncode == 0, (out + err).replace(folder, "<tmp>")
                assert streamed["coins_written"] == stats["txouts"] and streamed["base_hash"] == TIP
            finally:
                if child.poll() is None:
                    child.kill()
                child.wait(timeout=10)
            fifo_result = summarize(stream_db, MuHash3072)
            assert fifo_result == result
            receipt = {"cli_version": version, "btxd_sha256": DAEMON, "cli_sha256":digest(cli),
                       "blocks_sha256": FIXTURE, "profile": profile, "disablewallet": True, "networkactive": False,
                       "height": 2, "tip": TIP, "native_muhash": stats["muhash"], "native_utxos": stats["txouts"],
                       "dump_version": 9, "snapshot_sha256": digest(snap), "snapshot_bytes": snap.stat().st_size,
                       "stock_converter_sha256": digest(args.stock), "candidate_converter_sha256": digest(args.candidate),
                       "stock_exit": base.returncode, "stock_verdict": "unknown UTXO dump version 9",
                       "regular_file_exit": run.returncode, "fifo_exit": child.returncode,
                       "regular_file": result, "fifo": fifo_result}
        finally:
            if node.poll() is None:
                try:
                    call("stop", check=False)
                finally:
                    try:
                        node.wait(timeout=15)
                    except subprocess.TimeoutExpired:
                        node.terminate()
                        node.wait(timeout=10)
    args.output.write_text(json.dumps(receipt, indent=2) + "\n")
    print("Verified native, regular-file and FIFO MuHash and row counts at height 2.")

if __name__ == "__main__":
    main()
