# faststart: wait for an existing node during RPC warmup

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `a64d8940111ade161b8a762a10afca38e4f72be8`.

macOS ARM64, Python 3.11.14 and pytest 9.2.0. The same subprocess fixture stopped attach-only on stock and showed another launch attempt in the automatic cases. Both transient warmup paths reach the original checksummed fixture’s load after the fix, with zero daemon launches. Persistent warmup reached the one-second bound and performed no snapshot load. All 28 FastStart tests and 22 subtests passed.

Run the same test file on both trees with Python 3.11.14: `python3 -m pytest -q -p no:cacheprovider test/util/btx_faststart_test.py`. Composed run applies both patches at the base and invokes those two test files together.

Native daemon startup and official release archives. The CLI subprocess records and simulates RPC replies. The exit code is pinned to the current native CLI source.

- [stock-final.log](stock-final.log)
- [candidate-final.log](candidate-final.log)
- [composed.log](composed.log)
