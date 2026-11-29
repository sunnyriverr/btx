#!/usr/bin/env bash
set -euo pipefail
sha256sum -c records/candidate-binaries.sha256
export BTX_OPENSSL="$GITHUB_WORKSPACE/gui-pilot-runtime/openssl/bin/openssl"
/opt/hostedtoolcache/Python/3.12.16/x64/bin/python3 -B proposal/direct_check.py | tee records/direct.json
