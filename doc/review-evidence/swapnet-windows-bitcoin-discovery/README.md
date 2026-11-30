# Windows default Bitcoin Core discovery

Stock `12d49e6a57db4233223b1e1587ab4bb709ec5969`: 7 failed and 7 passed. Candidate `9a5deb5425d70bc3194391872bd9196ac0f011f1`: 14 passed. Both used macOS ARM64 and Python 3.11.14. The new fixture supplies temporary Windows-style profile paths and stubbed Bitcoin RPC responses. Empty marker files stand in for credentials. Embedded startup uses the real locator and binds the expected regtest wallet with the patch. Other cases cover redirected profile directories, Roaming with and without a cookie, four supported chain paths and ports, no-cookie behavior, and macOS and Linux defaults. The existing startup cases include the refusal to fall back from a saved policy.

To reproduce with the SwapNet requirements installed, copy the candidate test into the baseline at `contrib/swapnet/tests/test_windows_bitcoin_discovery.py`, then run the same command from each revision.

```sh
python3 -B -m pytest -q -p no:cacheprovider --tb=short --color=no \
    contrib/swapnet/tests/test_windows_bitcoin_discovery.py \
    contrib/swapnet/tests/test_embedded_startup_failures.py
```

Native Windows, live Bitcoin RPC, a BTX daemon build and funded swaps were outside the fixture. The candidate reads the documented profile environment variables. Bitcoin Core's native code selects the equivalent OS folders using its own APIs. [Core directory selection](https://github.com/bitcoin/bitcoin/blob/v32.1/src/common/args.cpp#L794-L807) · [Stock output](before.log) · [Candidate output](after.log)
