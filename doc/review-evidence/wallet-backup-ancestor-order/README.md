# wallet: export parent wallets before their nested children

Release source `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `d602a01f43667d70a3d1f4bc0106f943a9090b99`.

Offline macOS ARM64 regtest with retained wallet-enabled binaries at `6cec2975`. Stock wrote the child snapshot but exited before the parent and manifest. The same candidate command restored both wallets with their original public descriptors. Parent-first, single nested, and encrypted child-first controls restored before and after. The original loaded-wallet set stayed intact, and all nine maintained wrapper tests passed.

Run `python3 test/util/wallet_secure_backup_test.py` with the same test on both trees. The [native driver](native-wallet.py) was run once for each tree as `python3 native-wallet.py <retained-binaries> stock` or `candidate` with the corresponding wrapper under `wallet/{stock,candidate}/scripts/wallet_secure_backup.py`. Input hashes are recorded in the verdicts. Public logs normalize temporary host paths.

No funded wallets, encrypted source wallets, Windows/Linux, official package or full repository suite.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [native-wallet.py](native-wallet.py)
