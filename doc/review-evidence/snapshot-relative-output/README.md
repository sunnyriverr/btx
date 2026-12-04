# Relative output path in the snapshot release helper

The original script at `77dc086c46f13b66af9fdc5a4430f3fb6d64e494` created a dump in the node's regtest directory on a relative-path invocation, then failed with `FileNotFoundError` before writing a report or manifest. The corrected script wrote the dump where the caller requested and produced both files. The snapshot SHA-256 and size in the manifest matched the actual 480 bytes. The absolute-path case succeeded on both versions and generated identical dump bytes.

The script pair used one retained macOS arm64 daemon and CLI from `7d65025bb3bff27e4f6c2fdc95f33e4b859a2df5`, a two-block deterministic chain and disconnected walletless regtest. The node version is older than the tested generator source. The test used the `latest` mode. No mainnet, rollback snapshot, remote daemon or installer run.

From the PR source root, run `python3 test/util/generate_assumeutxo_test.py`. The new test checks the path actually passed to the dump RPC wrapper. Copy the new test file into the original checkout to see it fail against the prior script. The native comparison invoked `generate_assumeutxo.py` with `--snapshot-type latest --snapshot snapshot.dat --manifest-out manifest.json --json-out report.json` against the isolated local node, then repeated with an absolute snapshot path.

[Original native result](stock-native.json) · [Candidate native result](candidate-native.json) · [Original suite](stock-unit.log) · [New test on original tool](stock-regression.log) · [Candidate suite](candidate-unit.log)
