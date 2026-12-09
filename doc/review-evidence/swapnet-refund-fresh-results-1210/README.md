# swapnet: preserve prior refund qualification receipts

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `40aa57258577fbe6b67cf4168e8c78c10d3feffe`.

macOS ARM64, Python 3.11.14, pytest 9.2.0. Stock reached the injected launcher exit and left the older PASS in place. It rejected an explicit output option. The candidate refuses the used destination before lab activity and writes a new report with explicit output. The default and failed-launch controls pass. The matching group went from 54 passing and two failing tests to 56 passing, with 15 subtests.

On each tree, use the same regression source with Python 3.11.14: `PYTHONPATH=contrib/swapnet python3 -m pytest -q -p no:cacheprovider contrib/swapnet/tests/test_live_market*.py contrib/swapnet/tests/test_qualification*.py`. The composed run includes both patches on the same base.

Native daemon or chain refunds, Windows and concurrent operations against a shared lab. The tests simulate RPC, listener shutdown and process launch.

- [stock-final.log](stock-final.log)
- [candidate-final.log](candidate-final.log)
- [composed.log](composed.log)
