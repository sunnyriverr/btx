# Recovering SwapNet with the published Linux CPU package

The v0.34.17 Linux CPU package at `d442b682` successfully reopened an unfunded regtest wallet and its recovered SwapNet state. The restored SwapNet identity signed a fresh invitation that the node verified. The tested procedure is to export while the node is running, back up the native wallet separately, then use the offline restore command from the matching source checkout. The download contains 876 entries and omits the restore utility. [Verified release and run](results/receipt.json)

| Step | Observed result |
| --- | --- |
| Create a disposable wallet and sign an invitation | The packaged daemon verified the signature. The operator changed participation mode from taker to observe. |
| Export with the node running | The documented `btx_market.py recovery-export` command prompted twice with terminal echo disabled and used the published CLI. The encrypted bundle matched the SHA-256 reported at export. The native wallet was backed up separately. |
| Restore the native wallet on a fresh datadir | The destination initially listed zero wallets. Starting once with SwapNet disabled allowed the wallet to be restored before the daemon stopped, leaving the SwapNet destination empty. |
| Run the tagged offline restore tool | A wrong passphrase was refused with the destination still empty. The correct one restored the bundle. The restored vault and wrapping key matched the original bytes. |
| Reopen with the packaged daemon | Observe mode persisted. The same provider identity signed and verified a fresh invitation. The original files and backups remained unchanged. Both guest and daemon shut down cleanly. |

The run used Ubuntu 24.04.5 x86-64 userspace translated by Rosetta in an isolated Linux ARM64 VM. The release archive SHA-256 was `8de184bbe81d7062cb216d5c6bc44df8908e10791e5d302f8f5216184e8055d5`. The guest ran the shipped binaries and the tagged source tools, with Python 3.12.16 and cryptography 46.0.4. At completion the disposable regtest had zero peers, zero swaps and height zero. This establishes recovery of the wallet binding, signing identity and saved mode. Funded trade recovery, spending, the Atlas GUI and native x86-64 hardware are outside this result. [Guest output](results/guest.log) · [Runner](drill.py)

The patch corrects the shutdown order in the migration guide, points Atlas users to the available restore utility and gives the recovery guide the verified commands and prerequisites. The original guides still matched the release branch at the overlap check. Independent internal review found the commands, evidence and stated limits consistent. The VM's initial staging-only boot timed out waiting for the test driver. The completed boot ran the full drill once and exited zero. [Static checks](docs/verification.json) · [Matching source](https://github.com/btxchain/btx/tree/d442b6829da24f51bc3f58d360f3447abacbee94/contrib/swapnet/tools)
