"""Build the real release tar with the existing package fixture's inert binaries."""
import contextlib
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tarfile
import tempfile

DOWNLOAD = "doc/btx-download-and-go.md"
GUIDE = "doc/modelnet/generate.md"
ADAPTER = "contrib/modelnet/generate_local.py"
CLI = "contrib/modelnet/btx-model"
tree = Path(sys.argv[1]).resolve()
test = runpy.run_path(str(tree / "test/util/package_release_archive_test.py"))
fixture = test["PackageReleaseArchiveTest"]()
fixture.setUp()
fixture._stub_ship_gate()
with tempfile.TemporaryDirectory(prefix="btx-generate-archive-") as scratch:
    root = Path(scratch)
    src = fixture._build_source_root(root)
    for member in (DOWNLOAD, GUIDE, ADAPTER):
        destination = src / member
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(tree / member, destination)
    daemon, cli = fixture._write_binaries(root)
    with contextlib.redirect_stdout(sys.stderr):
        assert fixture.module.main([
            "--output-dir", str(root / "out"), "--version", "29.2",
            "--platform-id", "linux-x86_64", "--btxd", str(daemon),
            "--btx-cli", str(cli), "--source-root", str(src),
        ]) == 0
    with tarfile.open(root / "out/btx-29.2-x86_64-linux-gnu.tar.gz") as tar:
        members = {m.name.split("/", 1)[-1]: m for m in tar.getmembers()}
        homepage = tar.extractfile(members[DOWNLOAD]).read()
        link = re.search(rb"\[modelnet/generate\.md\]\(([^)]+)\)", homepage).group(1)
        assert homepage == (tree / DOWNLOAD).read_bytes()
        assert DOWNLOAD in members and CLI in members
        assert str(Path(DOWNLOAD).parent / link.decode()) == GUIDE
        print("Existing quick-start bytes and ModelNet CLI present.")
        print(f"Linked generation guide present: {GUIDE in members}")
        print(f"Generation adapter present: {ADAPTER in members}")
        if GUIDE not in members or ADAPTER not in members:
            sys.exit(1)
        guide = tar.extractfile(members[GUIDE]).read()
        adapter = tar.extractfile(members[ADAPTER]).read()
        assert guide == (tree / GUIDE).read_bytes()
        assert b"(../../contrib/modelnet/generate_local.py)" in guide
        assert adapter == (tree / ADAPTER).read_bytes()
        assert members[ADAPTER].mode == 0o755
        print("Generation guide and adapter exactly match source bytes; adapter mode 0755.")
        extracted = root / "generate_local.py"
        extracted.write_bytes(adapter)
        extracted.chmod(members[ADAPTER].mode)
        checkout = root / "fixture"
        checkout.mkdir()
        (checkout / "no-backend.gguf").touch()
        result = subprocess.run(
            [str(extracted), "--dir", str(checkout)],
            input='{"prompt":"fixture","max_new_tokens":1}\n',
            env={**os.environ, "PATH": str(Path(sys.executable).parent) + ":" + os.defpath,
                 "BTX_LLAMA_CLI": ""}, timeout=5, text=True, capture_output=True,
        )
        reply = json.loads(result.stdout)
        assert result.returncode == 2 and reply["ok"] is False
        assert reply["generated"] is False and "NOT_RUN" in reply["error"]
        print(f"Extracted adapter exit {result.returncode}: {json.dumps(reply)}")
