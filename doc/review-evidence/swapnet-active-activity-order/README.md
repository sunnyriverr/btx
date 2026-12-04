# SwapNet Activity visibility

The actual limited `listswaps` read, used by Atlas Activity, returned 100 synthetic terminal records and omitted two ongoing rows whose IDs sorted after them. The user guidance to inspect Activity before retrying is most useful when the user can find the ongoing record even without the ID.

The patch prioritizes ongoing rows and fills remaining capacity with terminal history. ID order is stable within each group. Both bounded SQL reads run under the existing store lock. Direct known-ID lookups and terminal-only lists retain their prior behavior. The fixture uses the actual Application and SQLite database with synthetic records. It runs no node, peer, trade or wallet action.

On macOS 26.7.3 ARM64, CPython 3.11.14 and pytest 9.0.2, with the repository test dependencies available, run from `contrib/swapnet`:

```sh
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
  python3 -B -m pytest -p no:cacheprovider -q -s --tb=short tests/test_swap_activity_order.py
```

Stock `e9efdc52013879524c12dd68edcfbd7237255405` passed 1/2. The candidate passed 2/2 with zero skips. Non-owner SQL scope was reviewed in source. [Stock](before.log) · [Candidate](after.log)
