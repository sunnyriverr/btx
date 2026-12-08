# faststart: reuse validated chainstate when discarding the snapshot

Base `8dc361b26a4d559f73e617b609af6c84711f5eec`. Candidate `5d7f0bb7ed532d7893eeb054fe6a5c63b759a553`.

Mac ARM64, CPython 3.12.12. Identical local-file and RPC fixture: two discard cases failed on stock and passed on candidate. All twelve matching controls held, including incomplete validation, wrong or missing anchors, RPC timeouts, keep/direct download and bad digest. All 29 candidate FastStart test methods passed.

Matched: python3.12 -B TREE/test/util/btx_faststart_test.py BTXFaststartTest.test_discard_uses_validated_active_anchor_when_snapshot_mirror_is_unavailable -v. Then run the full utility without the selector.

Local files, manifest loading and checksum verification were real. Node RPC and chainstate observations were simulated. Native daemon, mainnet, snapshot loading, signature validation of an official package and live mirrors were outside scope.

- [stock-baseline.log](stock-baseline.log)
- [candidate-matched.log](candidate-matched.log)
- [stock-controls.log](stock-controls.log)
- [candidate-controls.log](candidate-controls.log)
