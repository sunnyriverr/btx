# Offline bootstrap export completeness

On release-0.34.18 at 12d49e6a57db4233223b1e1587ab4bb709ec5969 the stock exporter returned zero for four incomplete local exports. With the patch it returned nonzero in all four cases. Both healthy controls gave the same 232 bytes before and after.

These tests use the Python command and real temporary files on macOS ARM64, Darwin 25.5.0, Python 3.9.6. No daemon or live chain is needed. Previously written complete records may remain in the destination on failure.

In a checkout of the tested base, download this evidence directory separately and run:

```sh
python3 "$EVIDENCE/check_export.py" contrib/linearize/linearize-data.py
# Stock returns 1 because the incomplete cases unexpectedly succeed.
git apply "$EVIDENCE/export.patch"
python3 "$EVIDENCE/check_export.py" contrib/linearize/linearize-data.py
python3 contrib/linearize/test_linearize_data.py
```

Set EVIDENCE to the absolute path of the evidence directory. The patched checks both return zero. The before and after JSON files record each exporter process status, output length and SHA-256.
