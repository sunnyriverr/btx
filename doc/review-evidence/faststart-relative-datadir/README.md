# FastStart relative data directory

Paired wrapper check on macOS ARM64 with Python 3.11.14. Stock script and utility baseline `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`; candidate `0b46eaddedca6322b69c720c615a7a96c2a084d0`. Used the same hash-verified retained native daemon and CLI from `7d65025bb3bff27e4f6c2fdc95f33e4b859a2df5`.

- [Stock native](stock-native.log) passed the absolute path and failed the relative path before reading the snapshot. Native btx-cli reported the generated config under the data-directory component twice.
- [Candidate native](candidate-native.log) passed both. Each copied the checksum-verified snapshot into the intended directory, kept the same tip, skipped the already-present snapshot and reported completion. Both disposable nodes stopped cleanly.
- [Stock utility](stock-unit.log) passed 23/24 and [candidate utility](candidate-unit.log) passed 24/24. The stock copy of the test used the same added regression. Run `python3 -B test/util/btx_faststart_test.py` from each inspected tree.

[Native harness](native-check.py) takes the tested script path. It uses retained btxd and btx-cli, their Python framework and a hash-pinned two-block regtest fixture. The harness generates the snapshot through the native RPC, uses a local manifest and attaches with `--no-start-daemon`. This comparison skips actual snapshot activation. The utility regression checks daemon launch and load argument construction with mocks. No clean standalone daemon launch, fresh snapshot activation, mainnet or other platform was qualified.
