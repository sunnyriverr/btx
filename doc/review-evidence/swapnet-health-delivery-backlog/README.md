# Count unacknowledged deliveries in node health

The real application RPC and a temporary SQLite journal reported 1 → 0 → 0 on stock after enqueue, send and reopen. The patch reports 1 → 1 → 1. Both versions report zero after acknowledgement and another reopen. No delivery was due during backoff on either version. The regression and adjacent journal polling tests passed 6/6.

## Reproduce

In a disposable checkout, use the tested Python dependencies in contrib/swapnet/requirements-tested-dev.txt and requirements-tested-runtime.txt. Run the following at the repository root. On stock, copy the new regression from the candidate at `75c8154ce93e66dc0c0ebbdf1fdc1f397a384d55` into the same path before running it. On the candidate, run it unchanged.

```sh
PYTHONPATH=contrib/swapnet python -m pytest -q contrib/swapnet/tests/test_daily_market_health.py contrib/swapnet/tests/test_journal_poll_skip.py
```

Base `12d49e6a57db4233223b1e1587ab4bb709ec5969`. macOS ARM64, Python 3.11.14.

Excluded from this result: Network transport, a native daemon and the full test suite. The test records a local send attempt and acknowledgement through the journal methods.
