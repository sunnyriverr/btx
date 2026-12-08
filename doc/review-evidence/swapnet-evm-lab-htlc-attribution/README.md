# test: reject non-HTLC value in SwapNet lab balance reports

Base `8dc361b26a4d559f73e617b609af6c84711f5eec`. Candidate `66ecb27fb21ec10e39a548abbaee331aaeba945a`.

macOS ARM64, Python 3.11.14 and pytest 9.2.0. Ran the same maintained balances CLI fixture on stock and candidate for ETH and BSC. Stock reported value_conserved=true and 50,000 locked and received with no contract activity. Candidate refused both before emitting a verdict, and all ten existing controls passed. The broader candidate suite passed 60 tests and 17 subtests.

Matched command: python3.11 -B -m pytest -q -p no:cacheprovider tests/test_qualification_lab.py -k balance_report. Broader qualification also ran test_live_market_restart.py, test_live_market_runner.py, test_live_market_spacing.py and test_daily_offer_selection.py.

The existing Python entry and report calculation were exercised. RPCs, chain receipts and wallet balances were fixtures. Native processes, mined transactions, real funds and comprehensive attribution of arbitrary transfers were outside scope.

- [before.log](before.log)
- [after.log](after.log)
- [qualification-stock.log](qualification-stock.log)
- [qualification-candidate.log](qualification-candidate.log)
