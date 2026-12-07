# swapnet: remove a withdrawn provider from the local catalog

Base `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `0ca83898f982f019d0f19ef073808b27eec01de7`.

macOS ARM64, Python 3.11.14. The real Python application and SQLite used deterministic signatures and simulated peer callbacks. Three matched cases failed on stock and passed after. Local list and discovery replies lost only the withdrawn provider across reopen, existing reservation and watermark were preserved, and an injected save error left the original state available for retry. The adjacent suite passed 72 tests.

From contrib/swapnet with this source on PYTHONPATH, use python -B -m pytest -p no:cacheprovider tests/test_market_application.py -k provider_withdrawal for the paired cases. The adjacent command and verdict are in the report.

Native P2P, settlement and remote revocation are outside this fixture. Remote copies retain existing expiry.

- [before.log](before.log)
- [after.log](after.log)
- [controls.log](controls.log)
