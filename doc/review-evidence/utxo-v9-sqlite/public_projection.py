"""Compare the public block-228000 snapshot's transparent rows to the release chainparams pin."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import sqlite3
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory


def compact_size(n):
    if n < 253:
        return bytes([n])
    for prefix, width in ((253, 2), (254, 4), (255, 8)):
        if n < 1 << (width * 8):
            return bytes([prefix]) + n.to_bytes(width, "little")
    raise ValueError("script size exceeds compact size range")


def snapshot_digest(db):
    # Match kernel/coinstats.cpp ApplyHash: snapshot order per txid, numeric order per vout.
    digest = hashlib.sha256()
    count = 0
    with sqlite3.connect(db) as con:
        rows = con.execute("SELECT txid, vout, value, coinbase, height, scriptpubkey FROM utxos ORDER BY rowid")
        for txid, group in itertools.groupby(rows, key=lambda row: row[0]):
            for _, vout, value, coinbase, height, spk in sorted(group, key=lambda row: row[1]):
                script = bytes.fromhex(spk)
                digest.update(bytes.fromhex(txid)[::-1])
                digest.update(struct.pack("<IIq", vout, 2 * height + coinbase, value))
                digest.update(compact_size(len(script)) + script)
                count += 1
    return count, hashlib.sha256(digest.digest()).digest()[::-1].hex()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("stock", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    expected = "c53b264565f1fdafdcb4de605c90d9a09ca2bdb484494688acd09e8738fec398"
    sha = hashlib.sha256(args.snapshot.read_bytes()).hexdigest()
    assert sha == "45392da4550a66ccd4ed949cc0e47cb2197dbf2fd238f79367c921adf8508890"
    with args.snapshot.open("rb") as f:
        header = f.read(51)
    declared = int.from_bytes(header[43:51], "little")
    assert int.from_bytes(header[5:7], "little") == 9
    assert header[11:43][::-1].hex() == "0104909051a017c9045faf7382627e89c5b83c4bbd3c1270706d5d2ef2ab0c87"
    with TemporaryDirectory() as temp:
        d = Path(temp)
        before = subprocess.run([sys.executable, str(args.stock), str(args.snapshot), str(d/"stock.sqlite")], capture_output=True, text=True,timeout=180)
        assert before.returncode == 1 and "unknown UTXO dump version 9" in before.stdout
        after = subprocess.run([sys.executable, str(args.candidate), "--transparent-only", str(args.snapshot), str(d/"result.sqlite")],capture_output=True,text=True,timeout=180)
        if after.returncode:
            raise RuntimeError(after.stdout[-800:] + after.stderr[-800:])
        rows, digest = snapshot_digest(d/"result.sqlite")
        result = dict(height=228000, input_sha256=sha, input_bytes=args.snapshot.stat().st_size,
                      stock_exit=before.returncode, stock_reason="unknown UTXO dump version 9",
                      candidate_exit=after.returncode, declared_outputs=declared, sqlite_rows=rows,
                      sql_hash_serialized_3=digest, release_chainparams_hash=expected)
        args.output.write_text(json.dumps(result,indent=2)+"\n")
        print(json.dumps(result))
        assert rows == declared == 141474 and digest == expected


if __name__ == "__main__":
    main()
