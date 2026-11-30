# Evidence: `pwc-cli-handoff`

- **Base commit:** `12d49e6a57db4233223b1e1587ab4bb709ec5969` (`release-0.34.18`)
- **Candidate head:** `fd501883351dbd7598a3cbb338582b61b435e6da` (`agy/pwc-cli-handoff`)
- **Platform:** macOS (`arm64`), Python 3.9

## Retained Raw Logs

- [stock.log](./stock.log) — Prospective stock run on `12d49e6a` (`3/7 passed, 4 failed`: 3 healthy controls pass; signed `ComputeJob` envelope handoff, envelope forbidden/type guards, signed `ComputeOffer` quote + `--rpcport`, and README `--trusted-issuer` fail).
- [candidate.log](./candidate.log) — Matched candidate run on `fd501883` (`7/7 passed, 0 failed`).
- [unit-suite.log](./unit-suite.log) — Maintained regression suite `python3 -m unittest test/util/pwc_cli_handoff_test.py` (`Ran 4 tests ... OK`).
