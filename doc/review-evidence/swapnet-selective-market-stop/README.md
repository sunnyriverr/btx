# swapnet: allow a maker to disable one market while its verifier is offline

The owner call failed with the injected RPC_DOWN error before the requested policy could be removed. The owner call disabled the selected pair. A new ordinary RFQ received no quote after the verifier recovered. The earlier firm quote remained visible, its quoted slot survived reopening and the reverse market remained installed. The same healthy disable and reopen preserved the reverse market, a reader could not disable it, and an offline enable still failed with RPC_DOWN.

## Reproduce

Use a disposable checkout with Python 3.11 and the project test dependencies installed. Run from `contrib/swapnet` with `PYTHONPATH=.` and `PYTHONDONTWRITEBYTECODE=1`. At candidate `03e366465c32dad01b3275500ca4fbeec87c7fc0`, run:

```sh
python3 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_daily_market_controls.py
python3 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_public_market.py::MarketTest::test_withdrawal_keeps_requester_bound_quote tests/test_market_application.py::ApplicationTest::test_pausing_maker_stops_new_public_allocation
```

To compare stock, copy only `tests/test_daily_market_controls.py` from the candidate into the same location at `12d49e6a57db4233223b1e1587ab4bb709ec5969`, then run the first command. The focused tests produced 1 failure(s) and one pass on stock, then 2 passes on the candidate. Two related tests passed on the candidate, with zero skips. The verifier outage and inventory were simulated. Existing signed quote and slot records were checked. No funded HTLC, native daemon or other OS was exercised. Existing firm offers still use the separate withdrawal command.

[Observed results](results.json) · [Stock output](before.log) · [Candidate output](after.log) · [Related controls](related.log)
