# SwapNet market CLI output notice

Exact base `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. The test invokes the production CLI entry point with a fixture read-only status reply. A real CP1252 text stream cannot encode the chosen Unicode output directory. Stock saved the entire result and exited 1. The same fixture with the candidate exits 0 and shows an ASCII note on stderr. Ordinary stdout path reporting, direct stdout result, native refusal, timeout and actual write-failure controls remain unchanged.

macOS 26.7.3 ARM64, Python 3.9.6. From `contrib/swapnet`, run `PYTHONPATH=. python3 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_market_cli_output.py tests/test_daily_market_cli.py`. Stock 11/12, candidate 12/12, zero skips. Composed the candidate with the pending [custom port change](https://github.com/btxchain/btx/pull/1101) at `7a1e08df099b3ca84f7f3f103aa2bed5cd03085b` and ran the same targeted command. The patches apply cleanly and the combined result passed 14/14.

The test exercises console path display after saving, using a real text encoder and a simulated status reply. It does not qualify actual Windows, native daemon, pipes or funded swaps.

[Stock](before.log) · [Candidate](after.log) · [Combined with #1101](composition.log)
