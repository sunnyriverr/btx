# faststart: enforce the RPC readiness deadline

Release source `9bd47ea80070612eda68f838e0b680f0ac579592`. Candidate `bb8901fcd7ec03106f7df52de49276469bb1f2f1`.

macOS ARM64 with Python 3.12.12. Three stalled subprocess cases outlasted the one-second setting and entered snapshot loading on stock. With the fix they stopped before loading. An initially stalled RPC did not start another daemon even when starting was allowed. Healthy zero-wait attachment and a post-launch connection retry both reached the same snapshot handoff. All 28 utility tests passed.

Run `python3.12 test/util/btx_faststart_test.py` on both source trees with the same maintained test file. The fixture uses real local subprocesses and local checksum-verified snapshot bytes, with controlled daemon and RPC responses. Personal paths in the logs are normalized.

No real daemon launch, native snapshot load, network transfer, official package, or full repository test suite.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
