# swapnet: pace signed provider catalog replies

Base `6cec29758fc9388515a1fa90d6c9cd4992d5aae9`. Candidate `613c66321e8bb17d02b024014e08e17a5b54c860`.

macOS ARM64 with real Python application and SQLite, signed fixture records and a controlled local send callback. Stock moved on after the local callback refused the first advert. Both new cases passed after the fix, and 17 targeted cases passed in total. In one combined native build with the hello change, the fresh loopback regtest observer read both expected signed adverts through a relay, CLI matched RPC, and all five daemons shut down cleanly. Readback took 5.82 seconds with pacing, compared with 0.55 seconds in the saved stock two-provider run.

From contrib/swapnet run `python -B -m pytest -q -p no:cacheprovider tests/test_provider_catalog_reply.py` with the regression applied to stock. On the candidate add `tests/test_service.py tests/test_bootstrap_status.py tests/test_market_application.py`. The combined native receipt identifies the separately built revision and original healthy baseline.

Peer acknowledgment, receiver-side loss under load, discovery beyond the existing request limit of 32 adverts, other platforms and a full suite.

- [before.log](before.log)
- [after.log](after.log)
- [native-combined.json](native-combined.json)
- [native-combined-build.json](native-combined-build.json)
