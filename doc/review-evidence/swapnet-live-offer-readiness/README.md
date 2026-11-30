# swapnet: report the full live offer count in market readiness

With 100 same-pair offers before the only reverse pair, the list returned 100 then one. Readiness returned 100 and the reverse pair was missing. Readiness and both list pages agreed on 101 offers. The reverse pair was present. With 101 distinct pairs, the total was 101, the summary contained 100 with explicit truncation, and the last pair remained retrievable through the filtered list. The same withdrawn and expired offers stayed excluded, leaving the one expected live pair and a true ready-verifier result.

## Reproduce

Use a disposable checkout with Python 3.11 and the project test dependencies installed. Run from `contrib/swapnet` with `PYTHONPATH=.` and `PYTHONDONTWRITEBYTECODE=1`. At candidate `061202cdc81d3b18f9d5b4e77757b74a17b34cdb`, run:

```sh
python3 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_daily_market_readiness.py
python3 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_public_market.py::MarketTest::test_pagination_does_not_stop_at_32 tests/test_market_application.py::ApplicationTest::test_default_observation_discovers_real_signed_offers
```

To compare stock, copy only `tests/test_daily_market_readiness.py` from the candidate into the same location at `12d49e6a57db4233223b1e1587ab4bb709ec5969`, then run the first command. The focused tests produced 2 failure(s) and one pass on stock, then 3 passes on the candidate. Two related tests passed on the candidate, with zero skips. The application, SQLite catalog and Ed25519 fixture signatures were real. Chain drivers were simulated. No native daemon, live peer network, chain settlement or cross-platform run was performed.

[Observed results](results.json) · [Stock output](before.log) · [Candidate output](after.log) · [Related controls](related.log)
