#!/bin/bash
set -euo pipefail
cd /quickstart
helper=/artifacts/btx-0.34.17/bin/btx-modeld
client=contrib/modelnet/btx-model
socket=./modelnet-data/modeld.sock
{
    uname -a
    cat /etc/os-release
    python3 --version
    sha256sum "$helper" /artifacts/btx-0.34.17/libexec/btx-modeld.real "$client"
    "$helper" -version
} > /results/guest-identity.log 2>&1

unset MODELD_SOCK BTX_MODELD_SOCKET
[[ ! -e ./e2e-scratch/modeld.sock && ! -e "$socket" ]]
"$helper" -modeldir=./modelnet-data -modelstorage=auto -modelbind=127.0.0.1:29447 -modelhost \
    > /results/helper.log 2>&1 &
helper_pid=$!
cleanup() {
    rc=$?
    trap - EXIT
    kill -TERM "$helper_pid" 2>/dev/null || true
    helper_rc=0
    wait "$helper_pid" || helper_rc=$?
    printf 'helper_shutdown %s\n' "$helper_rc" >> /results/exits.log
    exit "$rc"
}
trap cleanup EXIT
deadline=$((SECONDS+15))
until [[ -S "$socket" ]]; do
    kill -0 "$helper_pid"
    [[ "$SECONDS" -lt "$deadline" ]] || exit 20
    sleep 0.1
done
printf 'helper_pid %s\nhelper_socket %s\n' "$helper_pid" "$socket" > /results/socket-facts.log
[[ ! -e ./e2e-scratch/modeld.sock ]]
printf 'default_socket_absent yes\n' >> /results/socket-facts.log

stock_rc=0
"$client" doctor > /results/stock-doctor.stdout 2> /results/stock-doctor.stderr || stock_rc=$?
printf 'stock_doctor %s\n' "$stock_rc" > /results/exits.log
[[ "$stock_rc" -eq 1 ]]
grep -F 'socket not found: ./e2e-scratch/modeld.sock' /results/stock-doctor.stderr

export MODELD_SOCK="$socket"
"$client" --json doctor > /results/doctor.json 2> /results/doctor.stderr
printf 'corrected_doctor 0\n' >> /results/exits.log
mkdir fixture
python3 - <<'PY_FIXTURE'
from pathlib import Path
import struct
Path('fixture/model.safetensors').write_bytes(struct.pack('<Q', 2) + b'{}')
PY_FIXTURE
sha384sum fixture/model.safetensors > /results/fixture.sha384
"$client" --json host ./fixture '{"publish":false}' > /results/host.json 2> /results/host.stderr
printf 'corrected_host 0\n' >> /results/exits.log
model_id="$(python3 -c 'import json; print(json.load(open("/results/host.json"))["model_id"])')"
"$client" --json files "$model_id" > /results/files.json 2> /results/files.stderr
printf 'corrected_files 0\n' >> /results/exits.log
kill -0 "$helper_pid"
printf 'same_helper_alive yes\n' >> /results/socket-facts.log
