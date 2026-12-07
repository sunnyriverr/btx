"""Check the release-process instructions using public snapshot bytes and an offline RPC replay."""
import argparse
import hashlib
import json
import re
import runpy
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

EXPECTED = "08c52c8b34e878c4d48546cfec066bc48fceed51d7287b4ff7ec7b5727cf52c7"
PREFIX = "contrib/devtools/generate_assumeutxo.py"

mode, checkout, source_dir = sys.argv[1:]
repo, source_dir = Path(checkout).resolve(), Path(source_dir).resolve()
data = source_dir / "snapshot-201500.dat"
rpc = source_dir / "snapshot-201500.manifest.json"
raw = json.loads(rpc.read_text())
assert data.stat().st_size == 9202471
assert hashlib.sha256(data.read_bytes()).hexdigest() == EXPECTED
reader = runpy.run_path(str(repo / "contrib/faststart/btx-faststart.py"))
collector = runpy.run_path(str(repo / "scripts/release/collect_release_assets.py"))
doc = (repo / "doc/release-process.md").read_text().split("## Release integrity audit\n", 1)[1].split("\n## ", 1)[0]

def read_manifest(path):
    args = argparse.Namespace(snapshot_url=None, snapshot_manifest=str(path),
                              chain="main", snapshot_asset_base=None)
    url, digest, name, entry = reader["snapshot_from_args"](args)
    reader["require_snapshot_sha256"](url, digest, False)
    collector["validate_snapshot_inputs"](path.with_name(name), path)
    assert url == path.with_name("snapshot.dat").as_uri()
    assert name == "snapshot.dat" and digest == EXPECTED
    assert entry["snapshot_type"] == "rollback" and entry["snapshot_file_version"] == 9
    for field, source in (("height", "base_height"), ("blockhash", "base_hash"),
                          ("shielded_state_pin", "shielded_state_pin"),
                          ("txoutset_hash", "txoutset_hash"), ("nchaintx", "nchaintx")):
        assert entry[field] == raw[source], field
    print(f"FastStart resolved {name} with a required SHA-256. Snapshot header v{entry['snapshot_file_version']}. Metadata matches the RPC receipt.")

with TemporaryDirectory() as td:
    work = Path(td).resolve()
    if mode == "stock":
        assert "path=snapshot.dat rollback=201500" in doc and PREFIX not in doc
        shutil.copyfile(data, work / "snapshot.dat")
        receipt = work / "snapshot.manifest.json"
        shutil.copyfile(rpc, receipt)
        try:
            read_manifest(receipt)
        except KeyError as exc:
            assert exc.args == ("No snapshot entry found for chain 'main'",), exc
            assert not {"chain", "filename", "snapshot_sha256"} & raw.keys()
            print(f"Stock guide's raw RPC result was rejected: {exc}")
            print("Raw result has no published filename or snapshot SHA-256.")
            sys.exit(1)
        raise AssertionError("Expected raw RPC result to lack published metadata")
    assert mode == "candidate"
    block = next(block for block in re.findall(r"```(?:[a-z]+)?\n(.*?)```", doc, re.S)
                 if PREFIX in block)
    argv = shlex.split(block.replace("\\\n", " "))
    assert argv[:2] == ["python3", PREFIX]
    standin = work / "btx-cli-fixture"
    standin.write_text(f"#!{sys.executable}\n"
                       "import json, shutil, sys\n"
                       "assert 'dumptxoutset' in sys.argv and 'rollback=201500' in sys.argv\n"
                       "path = next(x.split('=', 1)[1] for x in sys.argv if x.startswith('path='))\n"
                       f"shutil.copyfile({str(data)!r}, path)\n"
                       f"print(json.dumps({raw!r}))\n")
    standin.chmod(0o700)
    stdout = subprocess.check_output([sys.executable, str(repo / PREFIX), *argv[2:],
                                      "--btx-cli", str(standin)], cwd=work, text=True)
    assert json.loads(stdout)["release_asset_manifest"]["sha256"] == EXPECTED
    read_manifest(work / "snapshot.manifest.json")
    assert hashlib.sha256((work / "snapshot.dat").read_bytes()).hexdigest() == EXPECTED
    print("Collector and FastStart accepted the manifest produced by the corrected guide command.")
