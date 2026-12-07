# mining: back up wallets selected by a nested name

Base `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `ee1471df82912ffd5e2ae1eff385fd62a715d7fe`.

macOS ARM64. The same shell fixture covered relative nested and absolute wallet selectors in both formats, and verified the exact selector reached RPC. Stock failed all four before RPC. The patch passed all four and the four maintained wrapper tests. With saved 7d65025b daemons in offline native regtest, both stock nested modes failed, flat controls restored, and all four patched nested and flat bundle and legacy cases restored the expected descriptor sets. Shutdown was clean.

Run test/util/mining_backup_wallet_test.py against the pinned wrapper and candidate. The native-probe recipe uses the same saved btxd and btx-cli for the paired wrapper runs and restores.

Native checks used disposable no-funds regtest wallets and the retained daemon revision. Windows, mainnet, and spendability after restore were outside the check.

- [before.log](before.log)
- [after.log](after.log)
- [controls.log](controls.log)
- [native-before.json](native-before.json)
- [native-after.json](native-after.json)
- [native.py](native.py)
