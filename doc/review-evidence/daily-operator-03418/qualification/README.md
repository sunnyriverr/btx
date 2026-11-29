# swapnet: correct the live market qualification runner import

The qualification command documented in #866 exited on import, even with `--help`. Import the exported `Application` under the same alias the embedded host uses.

On macOS ARM with Python 3.11, stock failed both offline regressions. After the fix, help exited 0, both tests passed, and an empty lab configuration still exited 2 with four gates marked `NOT_RUN`. These checks cover startup and request fields. No live RPC, funding, restart or settlement was exercised.

The request regression checks the arguments used for publishing an offer, requesting a quote and preparing a preview, including fees, minimum receive and missing required fields. The empty-lab control fails before any RPC. Python 3.11.14 and cryptography 46.0.4 were installed in the test environment.

## Reproduce

From a clean checkout at `ec77bf7c9d4211e247b016b5e2939613e684630f`, set `evidence` to the absolute path of this evidence directory. Run each line separately so that an expected stock failure does not stop the comparison.

```sh
git apply --include=contrib/swapnet/tests/test_live_market_runner.py "$evidence/change.patch"
python3 -B contrib/swapnet/qualification/live_market.py --help
python3 -B -m unittest discover -s contrib/swapnet/tests -p test_live_market_runner.py -v
git apply --exclude=contrib/swapnet/tests/test_live_market_runner.py "$evidence/change.patch"
python3 -B contrib/swapnet/qualification/live_market.py --help
python3 -B -m unittest discover -s contrib/swapnet/tests -p test_live_market_runner.py -v
scratch=$(mktemp -d)
printf '{}\n' > "$scratch/empty-lab.json"
python3 -B contrib/swapnet/qualification/live_market.py --lab "$scratch/empty-lab.json" --output "$scratch/partial-control"
```

Recorded outputs: [help-before.log](help-before.log), [help-after.log](help-after.log), [regression-before.log](regression-before.log), [regression-after.log](regression-after.log), [partial-control.log](partial-control.log). Paths in logs are abbreviated.
