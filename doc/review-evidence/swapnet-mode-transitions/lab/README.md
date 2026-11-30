# Mixed pause and settlement qualification plans

On macOS ARM64, Python 3.11.14 and pytest 9.2.0, the same fixture ran against #992 at `ddf8f27e39524fa96a6bcdefe63774770b9e94ac` and `279152b521efa44cb69283e2c7c7b310a971a5b3`. The actual CLI runner ran all four plans with simulated local RPCs and real participation checks. On stock, the first plan reached the second case in recovery on both participants and reported MODE_DISABLED. The patch restores maker before that requested case. Reverse order leaves the final pause in recovery. A standalone settlement still starts in maker. An earlier case failure still stops execution.

Matched suite: 1 failed and 11 passed before, 12 passed after. The suite includes the previous preflight, offer, and restart controls. Chain observations and operations in the new check are simulated. No native funded settlement ran.

For replay, copy `contrib/swapnet/tests/test_live_market_restart.py` from the new head into the earlier PR checkout, install the SwapNet Python requirements and pytest, and run on each checkout:

```sh
PYTHONPATH=contrib/swapnet python -m pytest -q -s contrib/swapnet/tests/test_live_market_restart.py contrib/swapnet/tests/test_live_market_runner.py contrib/swapnet/tests/test_daily_offer_selection.py
```

[Stock output](before.log) · [Candidate output](after.log)
