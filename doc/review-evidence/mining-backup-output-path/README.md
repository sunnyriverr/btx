# Mining wallet backup with a caller-relative destination

The original wrapper on `77dc086c46f13b66af9fdc5a4430f3fb6d64e494` ran from a different working directory than the node. Both relative calls used `--backup-dir=save here`. Both returned 1 after the node wrote a backup below its own working directory, leaving the requested caller directory without the wallet artifact. The corrected wrapper placed both outputs and receipts under the caller's requested directory. Its two relative and two absolute cases restored the 24,576-byte wallet backups and matched descriptor sets to the original wallet. The original absolute cases were healthy. Both test nodes stopped cleanly.

The native comparison used retained macOS arm64 BTX daemon and CLI from `7d65025bb3bff27e4f6c2fdc95f33e4b859a2df5`, a new unfunded wallet and disconnected regtest. The fixture did not retain wallet files or descriptor values. Native results on other platforms, encrypted or nested wallets, and spending were outside the check.

From the PR source checkout, run `python3 test/util/mining_backup_wallet_test.py`. The exact new relative-directory test failed in two subcases on the original wrapper. Existing repeat and concurrent filename tests passed in the candidate suite. The linked native recipe identifies the retained binaries and shows the actual disposable calls.

[Original native result](stock-native.json) · [Candidate native result](candidate-native.json) · [Original suite](stock-unit.log) · [New case on original](stock-regression.log) · [Candidate suite](candidate-unit.log) · [Native recipe](native.py)
