# Snapshot refusal and retry

macOS 26.5.1 ARM64, Python 3.9.6. The actual saved v9 snapshot is identified by SHA-256 in results.json. Stock refused it, created an 8192-byte SQLite file, and refused the next supported v2 conversion because the output existed. The patched tool refused v9 before writing. The v2 retry on the same path produced the expected UTXO row. An existing output stayed byte-identical.

To replay the two maintained tests in a disposable checkout with both commits fetched:

    git switch --detach 31fb01f775cbecd9c73faf644b1fc9dc9b7eee40
    python3 test/util/utxo_to_sqlite_output_test.py -v
    git switch --detach 12d49e6a57db4233223b1e1587ab4bb709ec5969
    git restore --source 31fb01f775cbecd9c73faf644b1fc9dc9b7eee40 -- test/util/utxo_to_sqlite_output_test.py
    python3 test/util/utxo_to_sqlite_output_test.py -v

Stock fails the absent-output assertion. The patch passes both tests. The maintained test uses synthetic metadata. The additional CLI run used the real saved snapshot and a one-coin supported fixture. These results cover the format refusal and successful v2 retry. Node sync, v9 conversion, and interruptions after conversion begins were outside the run.
