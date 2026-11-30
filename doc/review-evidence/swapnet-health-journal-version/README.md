# SwapNet journal version reported by health

Base `release-0.34.18` at `12d49e6a57db4233223b1e1587ab4bb709ec5969`. macOS 26.5.1 ARM64, Python 3.11.14. Real Python RPC handler and file-backed SQLite. No daemon or chain needed. This checks diagnostics and data retention. It does not qualify a downgrade.

| Path | Stock health / SQLite | Candidate health / SQLite |
|---|---|---|
| New file, first start and reopen | 3 / 2 | 2 / 2 |
| Existing version 2 journal, first market start and reopen | 3 / 2 | 2 / 2 |
| Unsupported future marker | Refused | Refused |

All four observations on each build gave the same complete SQLite schema fingerprint. Market tables existed. The marker written to the seeded version 2 journal survived both starts, and the health response kept the explicit migration warning. See [before](before.json) and [after](after.json).

With the project's SwapNet test dependencies present, point the evidence script at each checkout:

```sh
python3 check_schema.py /path/to/btx/contrib/swapnet
```

The maintained test is supplied by the code PR. Copy just that test onto a stock checkout to reproduce the before result. Run this command from each checkout:

```sh
python3 -m pytest -q contrib/swapnet/tests/test_market_journal_version.py contrib/swapnet/tests/test_runtime_recovery_v2.py::test_future_financial_schema_is_not_silently_downgraded
```

[Stock maintained tests](before-tests.log) · [Candidate maintained tests](after-tests.log). The seeded V2 journal was created by this revision's base Journal class. No older binary, historic user database, live wallet, network, or process rollback was used.

Three focused tests also passed on the previously verified #992 and #1019–#1024 source combination with #1027 and this patch applied by three-way file merge. These were the two new version cases plus #1023's pending-outbox test. [Combined result](compatibility.log)
