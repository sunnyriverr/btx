# test: pin the SwapNet lab build receipt before qualification

Base `9bd47ea80070612eda68f838e0b680f0ac579592`. Candidate `06a6326770e8a6ff2082f3c8eb63d85720d9ded0`.

macOS ARM64, Python 3.11.14 and pytest 9.2.0. Ran the actual lab receipt writer and qualification CLI in the maintained fixture. Stock returned two passing case rows with the replaced receipt. Candidate returned a precise preflight failure without RPC or case activity. Matching generated and legacy opaque receipts still passed. Five adjacent modules passed 56 tests and 17 subtests.

Focused runner: python3.11 -B -m pytest -q -p no:cacheprovider tests/test_live_market_runner.py. The broader qualification and #1284 composition logs give the adjacent verdicts.

Local receipt I/O and hashing were real. Simulated RPC and case outcomes drive the producer and runner regression. The production report label printed in the failing fixture is part of the tested report format. Native daemon, funded swap, source attestation and release operation were outside the fixture.

- [before.log](before.log)
- [after.log](after.log)
- [controls.log](controls.log)
- [composition.log](composition.log)
