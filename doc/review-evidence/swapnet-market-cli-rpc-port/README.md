# Market CLI custom RPC port

Pinned source `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. Both variants used the same wrapper regression on macOS 26.7.3 ARM64, Python 3.9.6, with the original fixture children and new port checks. Run from `contrib/swapnet` with `PYTHONPATH=. python3 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_daily_market_cli.py tests/test_market_cli_output.py`. Stock 11/13, candidate 13/13, zero skips. The candidate accepts the range boundaries and rejects out-of-range and non-numeric values before launch. The normal no-port behavior, native refusal and existing timeout handling passed on both.

The pinned retained v0.34.17 ARM64 CLI, SHA-256 `3460b8a1380cf9e6cfedc85ee737f6636140115f64a1f322ee73afb123bc85db`, exercised two ephemeral loopback endpoints with scripted status replies. The original wrapper rejected the flag with no request. With the fix, each invocation sent one read to the selected endpoint. The existing native CLI receives stdin arguments exactly as before. The retained client sends that request argument as a string; the fixture accepts that wire format. This check observes port routing, and does not exercise a native daemon or any wallet or signing action.

[Stock tests](before.log) · [Candidate tests](after.log) · [Native client results](native.log) · [Probe code](native_probe.py)
