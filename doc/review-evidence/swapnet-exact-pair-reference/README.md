# SwapNet exact-pair reference

On release base `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`, asking the read-only `getswappairreference` RPC about a specific pair can give an empty answer, even when the filtered public offers RPC finds three agreeing local offers for it. The first four pages of the unfiltered reference scan can all belong to other pairs. Filtering the chosen pair afterward never reaches the matching entries.

The patch passes the requested sell and buy assets into the existing catalog filter so they apply before each page fills. The four-page budget is unchanged. With no filter, the earlier catalog view is unchanged. No signature counting, reference-book merge, authorization or executable quote logic changes.

## Matched test

macOS 26.7.3 ARM64, Python 3.11.14 and pytest 9.2.0. From `contrib/swapnet` in the checkout, with its Python test dependencies available:

```sh
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
  python3 -B -m pytest -p no:cacheprovider -q --tb=short \
  tests/test_market_pair_reference.py
```

- In the matched stock run, the production catalog query found the three requested BTC→BTX rows but the exact-pair reference returned zero rows. The existing controls passed. [Stock output](before.log)
- With the fix, the exact-pair, sell-only and buy-only calls each returned the requested pair, with three agreeing providers and the expected reference of 100. The no-filter view still reflected its first four pages. Duplicate offers from one provider still count once, fewer than three providers produce no rate, and directory entries still take precedence for a provider. Both tests passed, zero skipped. [Candidate output](after.log)

The fixture calls the actual market application and SQLite public catalog on a disposable database with an injected clock. It seeds synthetic stored offer records and directory read data. No signed announcements, peer traffic, real wallet, funded swap, packaged RPC or native daemon was exercised.

Targeted GitHub searches for `getswappairreference` and exact-pair reference pagination found #1068 and #1108 covering directory capability counts and #990 covering the release. No equivalent targeted repair appeared in those results. [User-facing RPC shape](https://github.com/btxchain/btx/blob/77dc086c/doc/swapnet/RPC_MARKET.md)
