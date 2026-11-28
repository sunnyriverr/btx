# ModelNet preserve-rare smoke test

The exact patched smoke test passed in **33 seconds** on the unchanged v0.34.17 Linux CPU helper at `d442b682`. It used an isolated Linux guest with Ubuntu 24.04.5 x86-64 userspace running through Rosetta on Apple Silicon. A single regtest loopback seeder served both fresh fetchers. Ordinary peer-follow was off throughout, and the script made no manual fetch.

| Control | Result in the final script |
| --- | --- |
| Preservation on | Downloaded the seeder’s exact 10-byte model. The fetcher reported verified, complete and seeded. |
| Preservation off | The healthy fetcher remained empty for the 20-second window after seeing the model advertised. It recorded four observations of that same publisher. |

[Final combined invocation](maintained.log) · [Result and hashes](result.json) · [Guest identity](guest-identity.log)

The earlier two-invocation observation independently showed [preservation on](preserve-on.log) and [preservation off](preserve-off.log). Those two logs come from the preliminary fixture. The combined invocation above executed the exact file in the PR.

The [Linux CPU archive](https://github.com/btxchain/btx/pull/714#issuecomment-7239853086) matched SHA-256 `8de184bbe81d7062cb216d5c6bc44df8908e10791e5d302f8f5216184e8055d5`. The guest command was `MODELD=/artifacts/btx-0.34.17/bin/btx-modeld timeout --kill-after=5s 95s bash contrib/modelnet/e2e-preserve-rare.sh`. Stock-script execution, native x86-64 hardware, macOS helper execution, managed-node startup, mainnet and the aggregate suite were outside this run.

Credit to [MendeMatthias](https://github.com/btxchain/btx/issues/946) for the related standalone chain-binding report and [Jarek (jarekpiot)](https://github.com/btxchain/btx/issues/946#issuecomment-7117859896) for the independent Linux peer-follow confirmation.
