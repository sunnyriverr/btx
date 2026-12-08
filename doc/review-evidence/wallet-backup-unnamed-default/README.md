# wallet: include the unnamed wallet in secure backups

Release source `9bd47ea80070612eda68f838e0b680f0ac579592`. Candidate `18557653746f35bc65bbb0cc60b70586c4cc4524`.

Offline macOS ARM64 regtest using retained wallet-enabled `btxd` and `btx-cli` from `6cec2975`. Stock failed the unnamed directory and encrypted archive exports. The candidate restored both wallets from both formats with matching public descriptors. A temporarily loaded unnamed wallet was unloaded again. Named-only directory and encrypted restores passed on both. The two new maintained tests fail on stock and all eight pass after.

Native receipt: ran the same [regtest driver](native.py) with the verified binary input directory, once as `python3 native.py <retained-binaries> stock` and once as `python3 native.py <retained-binaries> candidate`. The driver expects each source under `unnamed/{stock,candidate}/scripts/wallet_secure_backup.py` beside it and the verified inputs to contain `bin/`, `lib/` and `BINARY-INPUTS.json`. The maintained checks were run with `python3 test/util/wallet_secure_backup_test.py` with identical test code on both trees.

No real funds, encrypted source wallets, viewing-key exports, Linux/Windows, full suite, or official package run.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [native.py](native.py)
