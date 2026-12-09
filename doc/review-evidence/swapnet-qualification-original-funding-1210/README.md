# swapnet: verify original funding in restart qualification

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `bf4ff35d06b2325a4879bbcfb488eab188c69ada`.

macOS ARM64, Python 3.11.14, pytest 9.2.0. The real qualification report writer returned PASS on stock for a substituted funding row. The candidate rejects the change, accepts the original and still refuses duplicate rows. The matching group passed 55 tests and 18 subtests after the change; stock had one expected subtest failure.

On each tree, use the same regression source with Python 3.11.14: `PYTHONPATH=contrib/swapnet python3 -m pytest -q -p no:cacheprovider contrib/swapnet/tests/test_live_market*.py contrib/swapnet/tests/test_qualification*.py`. The composed run includes both patches on the same base.

Daemon or wallet behavior, native chain settlement and pre-restart funding identity for the responder. The regression uses simulated RPC and restart. Repch1c’s same-head native routes are tracked independently.

- [stock-final.log](stock-final.log)
- [candidate-final.log](candidate-final.log)
- [composed.log](composed.log)
