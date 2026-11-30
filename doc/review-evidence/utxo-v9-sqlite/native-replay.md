## Native regtest cross-check

This check used the retained BTX v0.34.17 macOS ARM64 daemon and CLI identified in native.json. The fixture contains three regtest blocks, genesis through height 2. The test starts that daemon on an unused loopback port with the wallet and external networking disabled. It uses the diagnostic regtest MatMul parameters recorded in native.json to load the existing fixture. All runtime data is temporary. No test coins are spent.

The comparison calls dumptxoutset to create a v9 file. The stock converter refuses it. The candidate converts its transparent outputs, first from the file and then from a named pipe fed by a second native dumptxoutset. The comparison checks all stored fields by computing the database MuHash independently with the BTX Python test framework and comparing it with gettxoutsetinfo muhash from the same node and tip. The three rows include three coinbase outputs. The test does not establish release-daemon v0.34.18 startup, other platforms, spending, shielded-state restoration or the full functional suite.

To reconstruct the invocation with the recorded binary pair and Python 3.9+, decode the block fixture into an unused temporary directory. Supply the base and candidate paths to the converter and the test/functional path containing test_framework/crypto/muhash.py and chacha20.py. The DYLD paths are only needed by a Mac build linked to the matching Python framework.

```sh
python3 -c "from pathlib import Path; import sys; Path(sys.argv[1]).write_bytes(bytes.fromhex(Path('native_blocks.hex').read_text()))" "$scratch/blocks.dat"
python3 -B native_oracle.py --bin "$btx_bin" --blocks "$scratch/blocks.dat" --stock "$base/contrib/utxo-tools/utxo_to_sqlite.py" --candidate "$candidate/contrib/utxo-tools/utxo_to_sqlite.py" --framework "$base/test/functional" --python-runtime "$framework_parent" --port "$unused_port" --output "$scratch/result.json"
```

Both the supplied block fixture and the daemon are checked against the exact recorded SHA-256 before startup. The JSON captures the tip, both binary identities, both converter identities, node MuHash, SQLite row values and the two conversion results.
