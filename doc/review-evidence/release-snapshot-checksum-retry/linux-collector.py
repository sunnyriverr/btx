"""Compare the original and corrected collector against one saved Linux archive.

The snapshot bytes are inert test data. Nothing loads or publishes this bundle.
"""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys


EXPECTED_CPU = "2789f335e5a2fe923b611ebe7ff9d5379b62ec7c94dd591097e82236c4ea8e50"


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


def run(collector, label, archive, snapshot, manifest, bundle, fixed):
    command = [sys.executable, str(collector), "--output-dir", str(bundle),
               "--source", str(archive), "--required-platform", "linux-x86_64",
               "--snapshot", str(snapshot), "--snapshot-manifest", str(manifest),
               "--release-tag", "v0.34.18"]
    manifest.write_text(json.dumps({"snapshot_sha256": "00" * 32}))
    first = subprocess.run(command, text=True, capture_output=True, timeout=240, check=False)
    assert first.returncode != 0 and "Snapshot manifest SHA256 mismatch" in first.stderr
    residue = sorted(path.name for path in bundle.iterdir())
    print(f"{label}: mismatch refused; staged entries={residue}", flush=True)
    assert residue == ([] if fixed else [archive.name])

    manifest.write_text(json.dumps({"snapshot_sha256": digest(snapshot)}))
    retry = subprocess.run(command, text=True, capture_output=True, timeout=240, check=False)
    if not fixed:
        assert retry.returncode != 0 and "Output directory is not empty" in retry.stderr
        print(f"{label}: corrected checksum still blocked by the nonempty-output guard", flush=True)
        return
    if retry.returncode:
        print(retry.stdout, end="")
        print(retry.stderr, end="", file=sys.stderr)
        raise SystemExit(retry.returncode)

    checksums = dict(line.split("  ", 1)[::-1] for line in (bundle / "SHA256SUMS").read_text().splitlines())
    assert digest(bundle / archive.name) == checksums[archive.name] == EXPECTED_CPU
    assert (bundle / "snapshot.dat").read_bytes() == snapshot.read_bytes()
    assert (bundle / "snapshot.manifest.json").read_bytes() == manifest.read_bytes()
    assert checksums["snapshot.dat"] == digest(snapshot)
    print(f"{label}: corrected checksum passed in the same directory; exact archive and snapshot SHA-256 matched", flush=True)


def main():
    root = Path(sys.argv[1])
    archive = root / "btx-0.34.18-x86_64-linux-gnu.tar.gz"
    shutil.copyfile("/payload/vm/linux-cpu.tar.gz", archive)
    assert digest(archive) == EXPECTED_CPU
    snapshot = root / "input-snapshot.dat"
    snapshot.write_bytes(b"synthetic snapshot bytes, no chain state\n")
    manifest = root / "input-manifest.json"
    for label, tree, fixed in (("stock", "stock", False), ("candidate", "source", True)):
        collector = Path("/payload") / tree / "scripts/release/collect_release_assets.py"
        run(collector, label, archive, snapshot, manifest, root / label, fixed)


if __name__ == "__main__":
    main()
