#!/usr/bin/env bash
set -euo pipefail
w="$GITHUB_WORKSPACE"
b="$w/gui-pilot-runtime/qtbuild"
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
export BTXD="$b/bin/btxd" BITCOIND="$b/bin/btxd" BTXCLI="$b/bin/btx-cli" BITCOINCLI="$b/bin/btx-cli" BTX_OPENSSL="$w/gui-pilot-runtime/openssl/bin/openssl" TMPDIR="$scratch" XDG_RUNTIME_DIR="$scratch"
sha256sum -c records/candidate-binaries.sha256
case_name='wallet_bundlearchive.py --descriptors'
sha256sum product/test/functional/wallet_bundlearchive.py >records/test.sha256
rc=0
timeout --kill-after=15s 13m /opt/hostedtoolcache/Python/3.12.16/x64/bin/python3 product/test/functional/test_runner.py "$case_name" --configfile="$b/test/config.ini" -j1 --tmpdirprefix="$scratch" --resultsfile="$w/records/functional.csv" >"$scratch/runner.log" 2>&1 || rc=$?
# The full trace may contain disposable passphrases. Publish only named frames and verdict.
sed -nE '/File ".*wallet_bundlearchive\.py", line [0-9]+|^AssertionError|^wallet_bundlearchive\.py.*(Passed|Failed|Skipped)|^ALL.*(Passed|Failed|Skipped)/p' "$scratch/runner.log" | tail -20 | tee records/functional-summary.log
test "$rc" -eq 0
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('records/functional.csv')))
assert len(rows)==2 and {r['test'] for r in rows}=={'wallet_bundlearchive.py --descriptors','ALL'} and all(r['status']=='Passed' for r in rows),rows
print(rows)
PY
