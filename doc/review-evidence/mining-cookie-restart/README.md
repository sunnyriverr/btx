# Reconnect after a short RPC cookie gap

Run the maintained test on the corresponding checkout with `python3 -B test/util/mining_rpc_cookie_restart_test.py`. To compare the old helper, copy only the test into the base at `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. Both runs used macOS ARM64 and Python 3.11.14.

The test starts the real Python CLI and a disposable loopback HTTP responder. The responder accepts the first request, then simulates a connection loss during restart. In the failure case it removes the configured cookie before closing the connection. The original loop exits with FileNotFoundError. The candidate survives, reconnects, receives a 401 while presenting the old credential, reads the newly created cookie and receives the fourth reply. Both versions pass the control where the cookie is replaced immediately.

The responder emits markers only. The tests use throwaway credential strings and no native daemon, block production, real mining address or backend requirement check. The public original log replaces local path prefixes.

[Original and first failure](stock.log) · [Candidate and controls](candidate.log)
