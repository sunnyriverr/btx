# SwapNet Python SDK directory and pair reference reads

The native application offers a directory status read and a non-executable reference for an exact asset pair. The Python SDK rejected both method names before they reached the application, leaving local integrations unable to read them using the same client they use for readiness and offers. The fix adds the two documented read methods to its explicit list. [Native request catalogue](https://github.com/btxchain/btx/blob/77dc086c46f13b66af9fdc5a4430f3fb6d64e494/doc/swapnet/RPC_MARKET.md)

The matching fixture runs an in-process `MarketApplication` with temporary SQLite state and a non-owner observer. The directory response matches the direct application response. For pair reference, the fixture seeds three agreeing local observations and one for the reverse direction. The SDK sends the two exact asset selectors once and returns the same single-pair reference as the direct read. Existing readiness and public-offer reads still pass, and an unrelated node method never reaches the adapter.

## Matched test

macOS 26.7.3 ARM64, Python 3.11.14, pytest 9.0.2, cryptography 46.0.4. With the Python test dependencies available, run this from `contrib/swapnet`:

```sh
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
  python3 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_client_market_reads.py
```

- Stock `77dc086c46f13b66af9fdc5a4430f3fb6d64e494` passed 3/5. Both new calls raised `METHOD_NOT_FOUND` at the SDK before dispatch. [Stock log](before.log)
- The candidate passed all 5 tests with zero skips. Both SDK reads made exactly one application call and preserved the expected responses. [Candidate log](after.log)

The RPC adapter is in-process and the reference observations are seeded. The fixture does not run a daemon or exercise HTTP transport, peer traffic, wallet operations, executable quotes or funds.
