# test: verify the SwapNet refund lab shutdown before proceeding

Base `9bd47ea80070612eda68f838e0b680f0ac579592`. Candidate `2c34a2c0bbaddb90a513c849995885e0e60c08f5`.

macOS ARM64, Python 3.11.14. Both matched regressions failed on stock and passed after the change. The shutdown fixture observed the difference between the 3-second milestone and the listener closing at 5 seconds. The failing launcher reported exit 7 before an RPC poll. The healthy case used the saved argv and required both refunded stages and an unexposed secret. Four adjacent suites passed with 52 tests and 15 subtests, including the existing loopback port checks.

Matched baseline and candidate: python3.11 -B -m pytest -q -p no:cacheprovider tests/test_qualification_lab.py -k 'refund_waits_for_initiator or refund_reports_failed_restart'. Broader run: tests/test_qualification_lab.py tests/test_live_market_restart.py tests/test_live_market_runner.py tests/test_live_market_spacing.py.

Shutdown timing, RPC, restart and swap state in the regression are simulated. Existing port checks used real disposable loopback listeners. A native daemon, full process or peer isolation, signing, actual chains and funded swaps were outside the fixture.

- [before.log](before.log)
- [after.log](after.log)
- [qualification-stock.log](qualification-stock.log)
- [qualification-candidate.log](qualification-candidate.log)
