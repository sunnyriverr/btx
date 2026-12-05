# SwapNet quote requests with a taker clock ahead by up to two seconds

The baseline was `release-0.34.18` at `6cec29758fc9388515a1fa90d6c9cd4992d5aae9`. The patch was reproduced byte for byte in commit `146fa1fc0ec89d7aba161d84783da4780301539f`. JPP identified the issue during source review.

| Run | Result |
| --- | --- |
| [Baseline](before.log) | Four expected failures at +1 and +2 seconds across broadcast RFQ and public-offer routes. 13 passed. |
| [Patched](after.log) | All 38 cases passed across the market application, maker and public-market Python suites. Zero skips. |

Controls covered synchronized clocks, rejection at +3 seconds and at the exact expiry, strict acknowledgment timing, and reuse of the original quote after duplicate delivery or a lost-reply retry. The public-offer retry kept one slot and created no swap reservation.

Run from `contrib/swapnet` in an environment with the SwapNet Python and test dependencies installed. Put the patched `tests/test_market_application.py` on the unchanged baseline to run the same regression cases there.

```sh
python -B -m pytest -p no:cacheprovider -q --tb=short tests/test_market_application.py
```

For the patched run, add `tests/test_marketmaker.py tests/test_public_market.py` to the command.

macOS ARM64 with Python 3.11.14, pytest 9.2.0 and cryptography 46.0.4. The Python fixtures used disposable SQLite and test signing identities, with simulated transport and chain inventory. The experiment ended at quote receipt. Native daemon and transport, trade confirmation under skew, and funded settlement were outside the test scope.
