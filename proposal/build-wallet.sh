#!/usr/bin/env bash
set -euo pipefail
bash proposal/setup.sh
build="$GITHUB_WORKSPACE/gui-pilot-runtime/qtbuild"
export BTX_OPENSSL="$GITHUB_WORKSPACE/gui-pilot-runtime/openssl/bin/openssl"
sha256sum -c proposal/retained-binaries.sha256
test "$(df -Pk "$build" | awk 'NR==2{print $4}')" -gt 6291456
cmake -S product -B "$build" 2>&1 | tee records/configure.log
ninja -C "$build" -n btxd btx-cli > records/plan.txt
grep -F 'backup.cpp.o' records/plan.txt
grep -F 'bin/btxd' records/plan.txt
tail -1 records/plan.txt
ninja -C "$build" -j3 btxd btx-cli 2>&1 | tee records/build.log
sha256sum "$build/bin/btxd" "$build/bin/btx-cli" > records/candidate-binaries.sha256
