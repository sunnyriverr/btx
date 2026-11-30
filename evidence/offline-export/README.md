# Offline block export

On release-0.34.18 at `12d49e6a57db4233223b1e1587ab4bb709ec5969`, the exporter accepted all four incomplete inputs. The updated code at `2c9d05b4e498a4630aca82607d4d7c0dd3d340b3` exits 1 with a specific diagnostic for each. The missing-tail, truncated-tail and truncated-cached-block cases keep exactly the first 116-byte record. A wrong genesis leaves no output file. Both healthy inputs produce the same 232-byte archive.

Run the commands below in a clean checkout of the release commit. Set `EVIDENCE` to the absolute path of this evidence directory downloaded separately. Each command uses synthetic records in temporary files.

```sh
python3 "$EVIDENCE/check_export.py" contrib/linearize/linearize-data.py
# Expected status on the release is 1 because it accepts incomplete inputs.
git apply "$EVIDENCE/export.patch"
python3 "$EVIDENCE/check_export.py" contrib/linearize/linearize-data.py
python3 contrib/linearize/test_linearize_data.py
python3 "$EVIDENCE/check_controls.py" contrib/linearize
```

The last three commands return 0. The controls replace the intended truncation diagnostic with an unexpected exception, then append a spurious byte while preserving the correct diagnostic. The maintained regression and evidence checker both reject each replacement. The JSON files record the before, after and control results.

The tests ran on macOS arm64 with Python 3.9.6. Native block acceptance, RPC hash-list generation, Windows, Linux and the full functional suite remain untested.
