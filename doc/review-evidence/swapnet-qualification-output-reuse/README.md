# SwapNet qualification result directories

Invoking the native market runner again with a previous attempt's output directory could overwrite its qualification verdict. When the retry failed in preflight, the previous event log remained alongside the new failure report. The same directory then contained two different attempts' results.

The existing #1100 head `289edaebe96b7c691a4f42e27330fb04d1ff0f5f` reproduced this with the actual `main()`, disposable report and event files, and an injected preflight failure. The first attempt's PASS report was overwritten by the new FAIL report and the original event bytes were retained. The fixture observed three calls into the lab.

The patch reserves an output directory for one invocation before constructing the lab. An existing report, event log or in-progress marker causes exit 2 with instructions to choose a fresh directory. The four refusal cases each retained every original byte and made zero lab calls. An unused directory still wrote the expected partial preflight verdict and preserved an unrelated file. The existing fixture also passed its three healthy case schedules and the first-failure schedule, which keeps exit 2, the original failure and both later `NOT_RUN` entries.

## Tested on

macOS 26.7.3 ARM64, CPython 3.11.14, pytest 9.2.0 and cryptography 46.0.4. Ran 8 passes and 1 failure on the matched stock source and 9 passes on the candidate, with 11 passing subtests and zero skips on both. The first run used the guarded Daily Run launch and system Python 3.9 to reproduce the same overwrite. Then both versions ran with the supported CPython 3.11 interpreter.

From each checkout's `contrib/swapnet` directory, run:

```sh
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 python3 -B -m pytest -p no:cacheprovider -q -s --tb=short tests/test_live_market_restart.py tests/test_live_market_runner.py
```

[Stock log](before.log) · [Candidate log](after.log)

The fixture calls the actual CLI entrypoint and records local filesystem behavior. It simulates the lab RPC and case outcomes. Native nodes, networks, funding and actual settlement were outside this check. The in-progress marker control used an existing marker to represent a second invocation or interrupted attempt. There was no concurrent live lab run.

The follow-up changes only the operator runner, its existing test file and its release-testing guide. The older #1100 stop-on-first-failure behavior is preserved. Full PR base `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`.
