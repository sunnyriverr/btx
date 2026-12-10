# linearize: keep single-file exports intact across months

Release source `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `acb9cc93ead2fb797c9d8d000a02a58bedf201b8`.

macOS ARM64, Python 3.9.6, actual linearize CLI with generated January and February records. Both trees exited zero and reported two blocks. Stock kept only February (95 bytes); the candidate kept both records in order (190 bytes). Plain single-file, monthly and size-based directory modes and six existing controls passed.

Run `python3 -B contrib/linearize/test_linearize_data.py -v` with the identical test file on each tree.

No real chain data, node, mainnet bootstrap or full test suite.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
