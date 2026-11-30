# Hash list to offline export

Compare the prior #1003 head 2c9d05b4e498a4630aca82607d4d7c0dd3d340b3 with the branch containing the hash-list change. Run `python3 -B check_chain.py /path/to/checkout/contrib/linearize` for each. The script invokes both stock CLI entry points with a loopback fixture and generated block records. It uses explicit genesis, network magic and 80-byte synthetic header size. Each requested range is 0–1.

The stock short reply passed both commands and exported 95 of 190 bytes. Refusing the connection let the first command exit zero and write prose in the redirected list. The corrected producer exited one in both cases, so the status-checking harness skipped the consumer. Healthy retry against the same running fixture exported exactly 190 bytes. Valid replies received in reverse order produced the same archive after the fix. The attached JSON lines preserve both stdout-derived hashes and stderr, with local checkout prefixes removed from the old assertion trace.

Four maintained tests (including the exporter test) passed on macOS ARM using Python 3.9.6. A two-batch regression confirms a later failure preserves only complete preceding batches. Callers must honor the exit status. No network node, production chain or accepted native-block data was used.
