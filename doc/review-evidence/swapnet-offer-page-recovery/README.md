# SwapNet public-offer continuation recovery

The stock base was `release-0.34.18` at `6cec29758fc9388515a1fa90d6c9cd4992d5aae9`. The patched commit was `29318753c2a29aa2740e4c9d1df34b83d88ebd2a`. JPP identified the paging risk.

| Evidence | Stock | Patched |
| --- | --- | --- |
| [Python fixture baseline](python-before.log) and [candidate](python-after.log) | 4 failed, 1 passed | 5 passed |
| Native macOS ARM64, [stock](native-before.json) and [candidate](native-after.json) | Initial relay saw 8 of 9. The later observer saw all 9. | Both receivers saw all 9, including at the first checkpoint for the relay. CLI matched RPC. |

The Python fixture uses two in-process applications, disposable SQLite, test identities and simulated inventory. It models an ordinary unanswered continuation and local enqueue refusal, and checks pacing, bounded retries, late replies, refresh and cleanup. The candidate [targeted and adjacent suites](python-targeted.log) passed 30 cases.

Run from `contrib/swapnet` with the package and its Python test dependencies available. For before, use the patched test file on the stock production tree.

```sh
python -B -m pytest -p no:cacheprovider -q --tb=short tests/test_market_application.py -k offer_paging
python -B -m pytest -p no:cacheprovider -q --tb=short tests/test_market_application.py tests/test_public_market.py tests/test_public_request_retry.py
```

The native check used the same ordinary loopback regtest fixture with signed indicative offers and disposable wallets. The released transport limits and provider sync code were preserved. No swap was funded or settled. This evidence does not attribute the old native observation to a specific frame rejection and does not qualify large-catalog throughput. The native profile had directory bootstrap, ModelNet, Metal and ZMQ disabled. The [build receipt](native-build.json) records the achieved binary hashes and retained stock build.
