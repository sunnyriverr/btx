# mining: pass node connection options through wallet backup

Release source `9bd47ea80070612eda68f838e0b680f0ac579592`. Candidate `cedd4dac535496008f008712253dd6b24b9a4775`.

macOS ARM64 offline regtest with retained wallet-enabled `btxd` and `btx-cli` at `6cec2975`. Stock rejected the custom config before creating any output in either format. Both repaired formats restored the intended nested wallet, confirmed by matching public descriptors. Both original defaults also restored on stock and candidate, and the loaded-wallet set stayed intact. The fixture checks that config, chain and port are each needed. Bash 3.2 syntax passed and all five maintained Python tests passed after the fix.

Run the same [native driver](native.py) with the pinned inputs once as `python3 native.py <retained-binaries> stock` and once as `python3 native.py <retained-binaries> candidate`. Place the released and proposed scripts under `endpoint/{stock,candidate}/contrib/mining/backup-wallet.sh` beside the driver. The pinned native input directory supplies `bin/`, `lib/` and `BINARY-INPUTS.json`. Unit proof uses the same `python3 test/util/mining_backup_wallet_test.py` on both trees. Disposable local paths are normalized in the published verdicts.

No live miner, real funds, encrypted source wallet, Linux/Windows run, full suite, or official package test.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [native.py](native.py)
