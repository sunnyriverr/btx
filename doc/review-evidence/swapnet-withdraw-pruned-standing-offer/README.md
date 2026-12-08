# swapnet: withdraw the live successor of a pruned standing offer

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `5b23b7dcfa2c0560c9523a18c42ebc4c700d292d`.

Mac ARM64, Python 3.11.14. The matched case failed on stock after reopening beyond expiry and retention, with one listing on each side. The fix publishes the successor tombstone and removes both listings. The previous-ID retry works after reopening while the tombstone is retained, and renewal remains stopped. Adjacent suites passed 81 stock controls and all 82 candidate tests.

Matched: python3.11 -B -m pytest -q tests/test_standing_public_offers.py -k withdrawal_by_pruned_previous_offer. The adjacent run includes existing market application, retry and source-bound fixtures.

SQLite and signature generation/verification were real on disposable data. Time, transport and wallet/chain interactions were simulated. Native daemon, live public peers and funded swaps were outside scope.

- [6baa-stock-baseline.log](6baa-stock-baseline.log)
- [6baa-candidate-matched.log](6baa-candidate-matched.log)
- [6baa-stock-controls.log](6baa-stock-controls.log)
- [6baa-candidate-controls.log](6baa-candidate-controls.log)
