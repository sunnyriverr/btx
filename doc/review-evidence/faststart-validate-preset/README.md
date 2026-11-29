# Preserve the FastStart preset when snapshot metadata is refused

On release-0.34.17 at d442b6829da24f51bc3f58d360f3447abacbee94, a real FastStart CLI invocation against a scratch service datadir refused a missing local manifest and a direct URL without its required SHA-256. Both exited 1 before any RPC. Despite refusal each replaced faststart.conf, turning prune=0 and txindex=1 into the miner preset with prune=4096 and no txindex entry.

The patch resolves the snapshot metadata and enforces its existing digest requirement before writing the preset. With the same inputs both refused requests now preserve the original service configuration byte-for-byte. A valid local manifest and checksummed fixture payload still completed and selected the miner configuration on both stock and candidate. Failures used no node or network. For the healthy control a counting CLI stand-in supplied the node replies. No daemon started, no blocks were pruned, and no real snapshot validation or restart was exercised.

The maintained regression had two failing subcases on stock. All 19 FastStart tests passed after the change. Scope is input preflight. Download-time corruption, later node failures and general installation rollback are separate decisions. Existing trusted-pin, daemon, snapshot digest and header checks remain in place. Targeted public PR search found no matching fix.

Evidence: fixture.json (exit, exact settings, RPC calls), check_setup.py (repeatable scratch fixture), before.log and after.log. candidate.patch changes the script and its existing test file.

## Reproduce the CLI comparison

Use a POSIX host with Python 3.9 or later on PATH as `python3`, curl, and a writable temporary directory. Download [check_setup.py](check_setup.py) from this evidence commit, then run these commands from the directory containing the downloaded script. Both program inputs are pinned. Each run uses a new disposable directory and a counting CLI stand-in.

```sh
set -eu
inputs=$(mktemp -d)
mkdir -p "$inputs/stock" "$inputs/candidate"
curl -fsSL https://raw.githubusercontent.com/btxchain/btx/d442b6829da24f51bc3f58d360f3447abacbee94/contrib/faststart/btx-faststart.py -o "$inputs/stock/btx-faststart.py"
curl -fsSL https://raw.githubusercontent.com/sunnyriverr/btx/b9c1d0743f4ce8503cf150b6ae1ed5cb07cc0149/contrib/faststart/btx-faststart.py -o "$inputs/candidate/btx-faststart.py"
python3 check_setup.py --stock "$inputs/stock/btx-faststart.py" --candidate "$inputs/candidate/btx-faststart.py"
```

An exit code of zero means the printed results passed the assertions for the known failure, the repair and the controls. Existing clean checkouts work as well: supply the two script paths directly.
