# Bitcoin watch wallet readiness during a running SwapNet session

On macOS 26.5.1 ARM64 with Python 3.11.14 and native Bitcoin Core 32.1 regtest, the original release and the patch used the same explicit funding and watch wallet setup. Core unloaded only the watch wallet while the embedded Python host remained running. The asset entry returned by both listswapassets and getswapreadiness followed this sequence.

| Revision | Initially loaded | Watch wallet unloaded | Reloaded |
| --- | --- | --- | --- |
| 12d49e6a | ready | ready | ready |
| Candidate | ready | unavailable, WATCH_WALLET | ready |

Core reported only the funding wallet loaded between reads. Both wallet balances were zero and the mempool was empty. The synthetic BTX callback served an empty local wallet list. No live BTX daemon, Atlas, funded trade or native Windows/Linux run was exercised.

[Stock observations](before.json) · [Candidate observations](after.json) · [Fixture](check.py) · [Stock regression](unit-before.log) · [Candidate regression](unit-after.log) · [Five related suites](related.log)

With SwapNet's Python dependencies installed, run the same fixture against each checkout:

```sh
python3 check.py /path/to/checkout/contrib/swapnet /path/to/bitcoin-core-32.1/bin/bitcoind
```

The fixture verifies the Core SHA-256, creates its own temporary regtest datadir, reads both status RPCs and stops Core. Stock exits 1 on the readiness assertion. The candidate exits 0. The three maintained test cases are in contrib/swapnet/tests/test_bitcoin_watch_readiness.py. The 48-case related total includes those three.
