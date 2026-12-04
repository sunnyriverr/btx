# Snapshot paths containing an equals sign

The previous #1075 head at `1d369bb998ab62673503d697d0804cd573844728` failed to generate a relative snapshot under a directory named `chain=regtest`. The CLI rejected the converted path as an unknown named parameter. The updated generator sends the path as one explicit `path=` argument. It wrote the snapshot and reports in the staging directory. Its height-2 snapshot exactly matched the 480-byte plain-directory snapshot.

Both versions produced an identical 369-byte height-1 rollback dump and matching manifest in a plain directory. Both nodes returned to the original height-2 tip. The amended head also passed the original relative and absolute positive controls. The focused unit file passed all eight tests and both modes checked by the new unit case failed on the previous script.

The comparison used disposable, disconnected, walletless regtest nodes, a retained two-block fixture and the native macOS ARM64 daemon and CLI from `7d65025bb3bff27e4f6c2fdc95f33e4b859a2df5`. The fixture scripts describe the retained inputs and actual invocations. From the PR root, run `python3 test/util/generate_assumeutxo_test.py` for the unit suite. Rollback within an equals-sign directory, snapshot loading and production use were outside the comparison.

[Previous head results](stock-native.json) · [Amended results](candidate-native.json) · [Original controls on amended head](candidate-original-controls.json) · [Previous unit suite](stock-unit.log) · [New case on previous head](stock-regression.log) · [Amended unit suite](candidate-unit.log) · [Native comparison](native-check.py) · [Original controls](original-controls.py)
