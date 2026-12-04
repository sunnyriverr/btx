# SwapNet Litecoin asset IDs in the RPC catalog

The catalog is a validation reference for external consumers. On `e9efdc52013879524c12dd68edcfbd7237255405`, both SwapNet request schemas and the running Python application accept canonical Litecoin asset filters for `listswapproviders` and `searchswaps`. Validating the same filters against the catalog rejects them. Six catalog methods use the same outdated asset-family pattern in ten fields.

The candidate adds `ltc` to those ten catalog constraints. Each field accepts canonical BTX, BTC, Litecoin and EVM asset IDs and refuses an unsupported family. The read cases check buy and sell filters via the JSON-RPC and local request schemas, and exercise the real Python application’s read dispatcher against three synthetic provider records in disposable SQLite. They verify the matching provider, the absence of a liquidity guarantee, and that no peer messages are sent.

| Revision | Result |
| --- | --- |
| `e9efdc52013879524c12dd68edcfbd7237255405` with the new test | 14 failed, 10 passed, 0 skipped. The four application/schema parity cases reached catalog validation and the ten field checks reached the Litecoin assertion. [Stock output](before.log) |
| Same revision with the catalog correction | 24 passed, 0 skipped. [Candidate output](after.log) |

Both runs used macOS ARM64 26.7.3, Python 3.11.14, pytest 9.0.2 and jsonschema 4.26.0. Run from the checkout root with SwapNet’s Python test dependencies available.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
  python3.11 -B -m pytest -p no:cacheprovider -q --tb=short \
  contrib/swapnet/tests/test_rpc_catalog_litecoin.py
```

The fixture ran in-process. Submitting write RPCs, exercising the node or a packaged client, and funded swaps were outside the test scope.
