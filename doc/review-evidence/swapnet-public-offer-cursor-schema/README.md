# swapnet: accept the public offer page cursor in the request schema

Release source `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. Candidate `2d437fb9efe1411cb7d978a78f6406415995a38f`.

macOS ARM, Python 3.11. Stock rejected the first page’s text cursor. With the correction, a validating Python SDK caller using the application dispatcher and disposable SQLite read 32 then 8 distinct offers. The declared default matched omission. The numeric cursor was rejected. All 22 related Python tests passed.

In contrib/swapnet, install the declared test extras and run python -m pytest -q tests/test_public_market.py::MarketTest::test_pagination_does_not_stop_at_32. For the stock comparison, copy the same test file onto the base. The stock/candidate RPC logs also record an independent SDK-to-application fixture.

Native daemon, packaged clients, network peers and funded swaps were outside this check.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [stock-rpc.log](stock-rpc.log)
- [candidate-rpc.log](candidate-rpc.log)
- [related.log](related.log)
- [paging_rpc.py](paging_rpc.py)
