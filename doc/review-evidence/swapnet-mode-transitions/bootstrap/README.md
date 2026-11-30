# Bootstrap status across recovery mode

macOS ARM64, Python 3.11.14 and pytest 9.2.0. Stock `12d49e6a57db4233223b1e1587ab4bb709ec5969` and candidate `08cf3eba6681f8dbc34ec9a8969260ac0c7dc7a5` each ran the same fixture through the embedded RPC host and a temporary SQLite journal. The test starts without peers, connects a fixture peer, switches to recovery, reconnects after reopening the journal, and returns to taker mode. Connected peer counts are preserved. During recovery, both versions suppress discovery requests. Stock reports active; the patch reports paused. Both versions report awaiting a compatible peer initially and active after normal reconnect.

Matched suite: 1 failed and 9 passed before, 10 passed after. Peer lifecycle callbacks are simulated. No native daemon, live network or funded trade ran.

For replay, copy `contrib/swapnet/tests/test_bootstrap_status.py` from the candidate into the stock checkout, install the SwapNet Python requirements and pytest, and run on each checkout:

```sh
PYTHONPATH=contrib/swapnet python -m pytest -q -s contrib/swapnet/tests/test_bootstrap_status.py contrib/swapnet/tests/test_market_application.py contrib/swapnet/tests/test_embedded_startup_failures.py
```

[Stock output](before.log) · [Candidate output](after.log)
