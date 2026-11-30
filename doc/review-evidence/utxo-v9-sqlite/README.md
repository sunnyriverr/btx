# BTX v9 transparent UTXOs in SQLite

Tested converter commit `79f39094e783531dca8a16ba004a1acd81fbb9fa` on macOS ARM64. The opt-in mode reads the declared transparent outputs, requires the shielded section marker, consumes the remaining bytes and publishes the database. The shielded contents are opaque. This is an analytics export; the result cannot serve as a validated node snapshot. Use a destination filesystem with hard-link support.

**Public snapshot.** On the [published height-228000 dump](https://github.com/btxchain/btx/releases/tag/assumeutxo-228000), stock refused version 9. The candidate exported 141,474 rows. Reserializing every row from SQLite produced the exact transparent UTXO hash in the [pinned release chain parameters](https://github.com/btxchain/btx/blob/12d49e6a57db4233223b1e1587ab4bb709ec5969/src/kernel/chainparams.cpp). [Input SHA-256 and full result](public.json).

Run the following with the snapshot and separate base and PR checkouts. The checker verifies the snapshot identity before conversion.

    python3 public_projection.py "$snapshot" "$base/contrib/utxo-tools/utxo_to_sqlite.py" "$candidate/contrib/utxo-tools/utxo_to_sqlite.py" --output "$scratch/public.json"

**Live node.** A disconnected BTX v0.34.17 macOS regtest node wrote a v9 dump to disk and to a named pipe. Both conversions yielded the same three outputs and independently reproduced the node's MuHash. [Native results](native.json) and [replay instructions](native-replay.md). This used the retained two-block regtest chain from the offline block-export qualification.

**Compatibility.** On base and candidate, default v2 produced the same two rows, existing output bytes were preserved on retry and default v9 was refused. Both had the base's empty database side effect on default v9 refusal. That separate behavior is addressed by [#1015](https://github.com/btxchain/btx/pull/1015). A clean three-way merge with its exact head passed all four new test methods and both of its existing tests. The focused suite also exercised a 2 MiB FIFO, five error cases and a previously existing database. [Default controls](default-controls.json) and [composition result](compatibility.json).

    python3 test/util/utxo_transparent_projection_test.py -v

No shielded-state validation, snapshot loading, Windows, full mixed-script functional test or full suite. The native daemon was v0.34.17; the converter and expected public hash were taken from the v0.34.18 release branch.
