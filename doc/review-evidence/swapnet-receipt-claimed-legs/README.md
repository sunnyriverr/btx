# Report independently observed claims on settlement receipts

Used the real export and verify RPC handlers, a signed fixture agreement, SQLite and simulated BTX/BTC ledgers. Healthy → one verifier offline → healthy on the same unchanged receipt gave false/false/false on stock and true/false/true for the independent claim verdict on the patch. The available leg stayed visible. A missing claim, insufficient confirmations and a noncanonical observation each kept the verdict false. Wallet delivery stayed unverified. The new regression and adjacent market application tests passed 7/7.

## Reproduce

In a disposable checkout, use the tested Python dependencies in contrib/swapnet/requirements-tested-dev.txt and requirements-tested-runtime.txt. Run the following at the repository root. On stock, copy the new regression from the candidate at `a178d53118541cfa6a5344c498882fa37c8b3ad6` into the same path before running it. On the candidate, run it unchanged.

```sh
PYTHONPATH=contrib/swapnet python -m pytest -q contrib/swapnet/tests/test_market_receipt_reobservation.py contrib/swapnet/tests/test_market_application.py
```

Base `12d49e6a57db4233223b1e1587ab4bb709ec5969`. macOS ARM64, Python 3.11.14.

Excluded from this result: Native BTX, Bitcoin Core, EVM settlement, credited wallet amounts, a packaged CLI and a native Atlas session. The offline chain read was injected.
