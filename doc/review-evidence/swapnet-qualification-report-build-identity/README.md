# Qualification report build identity

The stand-alone `NATIVE_LIFECYCLE_REPORT.json` loses the candidate identity after preflight. Before this change, its case results could be shared separately from `events.json` and the lab files without the executable or receipt digest. Release reviewers have to recover those inputs before they can match the report to a binary.

The report now records these fields after preflight:

- `binary_sha256` is the measured hash of the executable file supplied in the lab config.
- `build_receipt_sha256` identifies the original receipt bytes. Older lab configs can still supply an opaque receipt.
- `harness_script_sha256` identifies the runner script independently from the candidate executable.

Preflight still requires the configured source manifest. The report omits its unverified value and does not attest that a running daemon matches the executable file.

The identity survives a later case failure. A rejected preflight leaves the identity out of the report and retains its failure reason.

## Matched test and controls

macOS 26.7.3 arm64, CPython 3.11.14 and pytest 9.0.2. With the project test dependencies installed, work from `contrib/swapnet`:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
  python3 -B -m pytest -p no:cacheprovider -q -s --tb=short tests/test_live_market_runner.py
```

The exact stock base `e9efdc52013879524c12dd68edcfbd7237255405` passed four test methods and five subtests. Two subtests failed when the actual `main()` report omitted build identity after a healthy case schedule and after a later case failure. The candidate passed all four methods and seven subtests. The report and stdout match, the exit remains 2, prior PASS/FAIL/NOT_RUN behavior stays visible, and a mismatched executable or missing receipt leaves no identity and reaches no RPC. Existing output reservation, pause and schedule controls also passed three tests and four subtests on the candidate.

[Stock](before.log) · [Candidate](after.log) · [Adjacent controls](controls.log)

The binary and receipt contain inert fixture bytes. RPC responses and case outcomes were scripted. No node, wallet, funded swap, or real qualification ran. The separate documented `--help` control runs in a subprocess and does not run preflight.
