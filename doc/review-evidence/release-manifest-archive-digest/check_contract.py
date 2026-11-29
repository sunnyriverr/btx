"""Run both normal command-line entry points on one offline synthetic release."""
from pathlib import Path
import hashlib
import importlib.util
import json
import subprocess
import sys
import os

HERE = Path(__file__).resolve().parent
SRC = HERE / "source"
evidence = HERE / "evidence"
phase = sys.argv[1]
assert phase in ("before", "after")

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def run(script, *args):
    env = {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1", "LC_ALL": "C"}
    cmd = [sys.executable, str(SRC / script), *map(str,args)]
    return subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=30)

# The tagged project's ELF builder creates toy Linux binaries for its own release tests.
modspec = importlib.util.spec_from_file_location("release_fixture", SRC/"test/util/verify_release_btxd_test.py")
mod = importlib.util.module_from_spec(modspec)
modspec.loader.exec_module(mod)
name = "btx-29.2-x86_64-linux-gnu.tar.gz"
archive = evidence/name
if not archive.exists():
    binary = mod.make_elf(["libzmq.so.5"], extra=mod.ZMQ_HELP)
    mod.write_tar(archive, {"btx-29.2/bin/btxd": binary, "btx-29.2/bin/btx-cli": binary})

results = []
for case in ("stale", "matched", "uppercase", "omitted", "wrong_manifest_checksum", "wrong_archive_checksum"):
    root = evidence/case
    root.mkdir(exist_ok=True)
    asset = root/name
    if not asset.exists():
        os.link(archive,asset)
    asset_hash = digest(asset)
    declaration = {"name": name, "size_bytes": asset.stat().st_size}
    if case != "omitted":
        declaration["sha256"] = "0"*64 if case == "stale" else (asset_hash.upper() if case == "uppercase" else asset_hash)
    manifest = {"release_tag": "v29.2", "checksum_file": "SHA256SUMS", "signature_file": None,
                "assets":[declaration], "platform_assets":{"linux-x86_64":{"platform_id":"linux-x86_64", "asset_name":name,"kind":"primary_binary_archive","archive_format":"tar.gz"}}}
    manifest_path = root/"btx-release-manifest.json"
    manifest_path.write_text(json.dumps(manifest, sort_keys=True) + "\n")
    manifest_hash = digest(manifest_path)
    listed = "f"*64 if case == "wrong_manifest_checksum" else manifest_hash
    listed_asset = "f"*64 if case == "wrong_archive_checksum" else asset_hash
    (root/"SHA256SUMS").write_text(f"{listed}  {manifest_path.name}\n{listed_asset}  {asset.name}\n")

    p = run("scripts/release/publish_github_release.py", "--repo", "example/btx", "--tag","v29.2","--bundle-dir",root,"--dry-run")
    target = evidence/f"install-{phase}-{case}"
    i = run("contrib/faststart/btx-agent-setup.py", "--release-manifest",manifest_path,"--platform","linux-x86_64","--install-dir",target,"--no-start-daemon","--json")
    for side, cp in (("publisher",p),("installer",i)):
        (evidence/f"{phase}-{case}-{side}.log").write_text(f"exit={cp.returncode}\n{cp.stdout}{cp.stderr}")
    installed = False
    if i.returncode == 0:
        result = json.loads(i.stdout)
        installed = all(Path(result[k]).is_file() for k in ("btxd","btx_cli"))
    row = dict(case=case, archive_sha256=asset_hash, advertised_sha256=declaration.get("sha256"),
               manifest_sha256=manifest_hash, manifest_sha256_in_sums=listed, archive_sha256_in_sums=listed_asset,
               publisher_exit=p.returncode, installer_exit=i.returncode, both_binaries_installed=installed)
    print(case, p.returncode, i.returncode, installed, flush=True)
    results.append(row)
(evidence/f"{phase}-contract.json").write_text(json.dumps(results,indent=2)+"\n")
for row in results:
    case = row["case"]
    good = case in ("matched","uppercase","omitted")
    assert (row["publisher_exit"] == 0) == (good or (phase=="before" and case=="stale")), row
    assert (row["installer_exit"] == 0) == good, row
    assert row["both_binaries_installed"] == good, row
