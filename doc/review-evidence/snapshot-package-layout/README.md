# Mining snapshot runbook package layout

The original copied wrappers each exited 127. Both reached their sibling payloads through the corrected package paths. The actual mining helper printed help on both the package and source routes. [Outputs](results.json) and [input hashes](archive.json).

The entire compressed archive was hashed before retaining the two shell launchers and mining helper. The helper is byte-identical to the source checked out at `12d49e6a57db4233223b1e1587ab4bb709ec5969`. The local fixture used macOS 26.5.1 ARM64, Bash 3.2.57 and Python 3.9.6. Stand-ins reported the target and accepted only the expected version argument. A shell function checked the service-user argument without changing users or ownership. The full mining invocation was captured as arguments only. Section 2's snapshot checksum and signature instructions matched byte for byte.

## Reproduce

From a BTX checkout containing the base and tested commit, set `PROOF` to this evidence folder and run the commands in Bash. They stream a 125,494,841-byte public archive and retain only three shell scripts. The path check uses an isolated temporary directory. Use Python 3.9 or later.

```bash
set -eu
set -o pipefail
scratch=$(mktemp -d)
git show 12d49e6a57db4233223b1e1587ab4bb709ec5969:doc/btx-mining-node-snapshot-runbook.md > "$scratch/stock.md"
git show 841f6bf736b6236aeadbfca8dad8ff794af13985:doc/btx-mining-node-snapshot-runbook.md > "$scratch/candidate.md"
curl -fsSL https://github.com/btxchain/btx/releases/download/v0.34.18/btx-0.34.18-x86_64-linux-gnu.tar.gz | python3 "$PROOF/capture.py" "$scratch/members"
python3 "$PROOF/check_layout.py" "$scratch/stock.md" "$scratch/candidate.md" "$scratch/members"
```

[Bas's Ubuntu WSL checks, §6](https://github.com/btxchain/btx/pull/990#issuecomment-7260236053) ran the real x86-64 archive, reached regtest RPC and retained height 1 after restart. This local fixture did not execute the Linux binaries, change privileges, load a snapshot or start mining.
