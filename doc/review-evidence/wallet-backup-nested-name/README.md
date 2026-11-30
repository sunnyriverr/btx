# Nested wallet directory backup

Stock wrapper at 12d49e6a57db4233223b1e1587ab4bb709ec5969 and candidate d3f9902bcdbb04fe3faf4ae8326570198d38bd0e, on macOS arm64. Both ran with the same retained BTX v0.34.17 daemon and CLI and Python 3.11.14. The fixture created fresh zero-balance regtest wallets named regular and team/cold, with peer networking disabled.

| Wallet and format | Stock | Candidate |
| --- | --- | --- |
| team/cold, directory | Exit 1, Wallet backup failed | Exit 0, team/cold/cold.backup.dat, restored descriptors match |
| regular, directory | Export and restore pass | Export and restore pass |
| team/cold, encrypted archive | Export and restore pass | Export and restore pass |
| regular, encrypted archive | Export and restore pass | Export and restore pass |

The original wrapper already uses the whole wallet name to select its output directory. Using the full name again when constructing the database backup basename duplicated the parent component. The candidate uses the directory's leaf for the file name. The manifest and index were checked against each output. Both daemons exited cleanly. Binary identities, exact outcomes and paths relative to the disposable backup directory are in [stock.json](stock.json) and [candidate.json](candidate.json).

The maintained six-test Python suite passed on the candidate. The nested-name assertion failed when run against the stock wrapper, while its flat-name subtest passed. [Stock regression log](stock-regression.log) · [Candidate unit log](wrapper-unit.log)

Replay the maintained check from the project root with `python3 test/util/wallet_secure_backup_test.py`. To reconstruct the native check, create regular and team/cold on an offline disposable regtest node. Invoke `scripts/wallet_secure_backup.py --cli PATH_TO_BTX_CLI --datadir SCRATCH --output-dir OUTPUT --cli-arg=-regtest --skip-viewing-keys --wallet team/cold`. Repeat with a fresh destination for each name and mode. In archive mode add `--encrypt-output` and use disposable passphrases through the prompts. Restore each created backup into a new disposable wallet and compare `listdescriptors false`. For the encrypted branch use `restorewalletbundlearchive`. This is a reconstruction of the retained native runner.

Native comparison used the older daemon, whose public backup RPCs are used by the pinned Python wrapper. A v0.34.18 daemon, other platforms, funded spending and the full suite were outside this check.
