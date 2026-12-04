# Native SwapNet qualification checklist

The stock guide selected four exact native scripts. It omitted `feature_swapnet_market.py --descriptors`, which is also absent from the default BTX group. The candidate resolves the added name to the registered descriptor variant and keeps all four other selections and arguments with no duplicates.

The probe evaluates only the pinned `test_runner.py` explicit-name selection loop on macOS ARM64 with Python 3.9.6. It imports no test modules and launches no daemon or native functional test. The pinned runner has Git blob `db073a47d304ddda0f752b749de3742f4ffc6844`. For the same check, save the [pinned runner source](https://github.com/btxchain/btx/blob/77dc086c46f13b66af9fdc5a4430f3fb6d64e494/test/functional/test_runner.py) as `runner-stock.py` and pass the before and after guides to the same probe.

```sh
python3 check_selection.py runner-stock.py /path/to/doc/swapnet/TESTING_AND_RELEASE.md
```

[Selection probe](check_selection.py) · [Stock selection](before.log) · [Candidate selection](after.log)
