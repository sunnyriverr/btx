# swapnet: clarify offline recovery destination errors

Base `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `e44576564ccaed8eabec71ff794ff5df6bbb3b72`.

macOS ARM64, Python 3.11.14, actual restore CLI with a disposable encrypted bundle and real SQLite. Stock had two diagnostic failures and 15 passes. Candidate passed all 17 cases. The 0755 directory stayed empty and unchanged, the existing file kept its bytes and mode, and both absent and owner-private empty destinations restored. Invalid password, wrong genesis and invalid bundle refusals still passed.

From contrib/swapnet with that source on PYTHONPATH, run python -B -m pytest -q -p no:cacheprovider tests/test_restore_tool.py tests/test_runtime_recovery_v2.py.

Coverage is offline with synthetic bundle state on POSIX. Windows ACLs, native settlement and real wallet recovery are outside this run.

- [before.log](before.log)
- [after.log](after.log)
