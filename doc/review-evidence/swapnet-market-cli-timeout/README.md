# Report uncertain market cli completion after timeout

The actual Python command entry point ran a real fixture child with one observe-mode request over stdin. Stock reported only the child timeout. The candidate reported unknown completion and told the operator to check node state before retrying. Both ran the child once and removed the incomplete response. Refusal preserved exit 7 and its diagnostic. Success preserved exit 0 and the saved JSON. The two new cases and all nine existing output tests passed with zero skips.

## Reproduce

Use macOS ARM64 and Python 3.11 with SwapNet dependencies installed. Check out each revision in a separate disposable checkout. On the baseline, copy the candidate's new test to the same path before running it.

- Baseline 12d49e6a57db4233223b1e1587ab4bb709ec5969
- Candidate 8387ae3a226d19bc27d138e6e2d31bfb91ca4b9c
- Regression file contrib/swapnet/tests/test_daily_market_cli.py

```sh
python3 -B -m unittest discover -s contrib/swapnet/tests -p test_daily_market_cli.py -v
python3 -B -m unittest discover -s contrib/swapnet/tests -p test_market_cli_output.py -v
```

The harness shortens the timeout from 180 seconds to two. Native btx-cli, a running daemon, chain activity and wallet activity were outside this check.

[Baseline](before.log) · [Candidate](after.log) · [Existing controls](existing.log)
