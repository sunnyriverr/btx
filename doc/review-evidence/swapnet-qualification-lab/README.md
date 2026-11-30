# Qualify the intended public offer on a validated lab

With controlled native RPC replies, #992 at its original head requested the first same-pair offer when the intended offer was on a later page or absent. It set maker mode on one or both participants before a later endpoint failed preflight. The revised runner read the later page without a mining step, requested the published maker and offer exactly once and sent no request when the exact offer was absent. Invalid participant or miner chains caused zero maker-mode changes. Healthy preflight validated every endpoint before enabling both makers once. Four new cases and both earlier entry-point tests passed with zero skips.

## Reproduce

Use macOS ARM64 and Python 3.11 with SwapNet dependencies installed. Check out each revision in a separate disposable checkout. On the baseline, copy the candidate's new test to the same path before running it.

- Baseline 9eb0da77c33f82dee6a8ef1cbd2f0aa4018bcef5
- Candidate 3bf0e4aa345e7c3ed431b0326053914e2f7b2d8e
- Regression file contrib/swapnet/tests/test_daily_offer_selection.py

```sh
python3 -B -m unittest discover -s contrib/swapnet/tests -p test_daily_offer_selection.py -v
python3 -B -m unittest discover -s contrib/swapnet/tests -p test_live_market_runner.py -v
```

Controlled RPC replies and deterministic polling. The fixture uses the actual lab methods and the existing command entry-point test. No daemon, real mining, funded swap, or restart ran. A failure during a mode-change RPC after successful preflight is outside the checked ordering.

[Baseline](before.log) · [Candidate](after.log) · [Existing controls](existing.log)
