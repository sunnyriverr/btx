"""Offline comparison against the verified CPU archive list and release Git blobs."""
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess

import sys
repo, docs = (Path(v).resolve() for v in sys.argv[1:])
path = Path("contrib/mining/README.md")
meta = {"tag_commit": "12d49e6a57db4233223b1e1587ab4bb709ec5969"}
entries = {entry["name"]: entry for entry in json.loads((docs / "pinned-directory.json").read_text())}
members = set((docs / "archive-members.txt").read_text().splitlines())
bundled = {Path(m).name for m in members if "/contrib/mining/" in m and Path(m).suffix in (".sh", ".py")}
source_only = {name for name in entries if Path(name).suffix in (".sh", ".py")} - bundled
old = subprocess.check_output(["git", "-C", str(repo), "show", meta["tag_commit"] + ":" + str(path)], text=True)
new = (repo / path).read_text()
def script(name):
    return subprocess.check_output(["git", "-C", str(repo), "cat-file", "blob", entries[name]["sha"]], text=True)
def verified_blob(text):
    data = text.encode()
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
assert verified_blob(old) == entries["README.md"]["sha"]

help_scripts = {name for name in bundled if "--help|-h)" in script(name)}
start, backup = script("start-live-mining.sh"), script("backup-wallet.sh")
assert all(key in start for key in ["--cli=*)", "--daemon=*)", "--wallet=*)", "--datadir=*)", "require_command jq"])
assert all(key in backup for key in ["BTX_WALLET_BACKUP_FORMAT:-bundle", "wallet_cli backupwalletbundle", "wallet_cli backupwallet ", "wallet_cli listdescriptors true"])
def checks(text):
    included = set(re.findall(r"^- `([\w.-]+\.(?:sh|py))`:",text,re.M))
    linked = {name for name in source_only if entries[name]["html_url"] in text}
    tail = text[text.rfind("\nStop:"):]
    listed_help = set(re.findall(r"`([\w.-]+\.sh)`",tail))
    return {
        "bundled_list": {"pass": included == bundled, "documented": sorted(included)},
        "source_only_links": {"pass": linked == source_only, "linked": sorted(linked)},
        "manual_archive_paths": {"pass": all(x in text and y in members for x,y in [
            ('--cli="$PWD/bin/btx-cli"','btx-0.34.18/bin/btx-cli'),
            ('--daemon="$PWD/bin/btxd"','btx-0.34.18/bin/btxd'),
            ('contrib/mining/start-live-mining.sh','btx-0.34.18/contrib/mining/start-live-mining.sh')
        ]) and '--datadir="$HOME/.btx" --wallet=miner' in text and 'install `jq`' in text},
        "bundle_and_legacy": {"pass": all(word in text for word in ["`backupwalletbundle` by default","`--format=legacy`","descriptor and metadata"])},
        "help_options": {"pass": help_scripts == listed_help, "actual_help_scripts": sorted(help_scripts)},
        "roadmap_source": {"pass": ("blob/" + meta["tag_commit"] + "/doc/btx-matmul-v4.7-transition-roadmap.md") in text},
    }
results = {label: checks(text) for label,text in [("before",old),("after",new)]}
assert not any(v["pass"] for v in results["before"].values()), results
assert all(v["pass"] for v in results["after"].values()), results
assert results == json.loads((docs / "checks.json").read_text())
print("Stock failed six documentation checks. The candidate passed all six.")
