# Explicit RPC cookie with fallback config credentials

Compared prior PR #1085 head `ac4075e559c1fe9ef8dc4da1fff23a17911ce645` with `0762d6dc10ae59afd9e3237b3c4b1b71b08c41c9` on macOS ARM64, Python 3.11.14. Identical fixture in both trees: `python3 -B test/util/mining_rpc_cookie_restart_test.py`. To reconstruct the prior-head comparison, copy only that test file from the candidate to the prior tree.

- [Prior head](stock.log): one failure in four cases. The real helper printed no successful reply markers with an explicit cookie and fallback credentials in the helper's config.
- [Candidate](candidate.log): all four passed. The helper printed the first and fourth reply markers, with a disconnect and then a simulated 401 in between.
- On both revisions, the two existing restart controls passed, as did the resolver assertions for a complete explicit password pair and for config-only credentials.

Disposable loopback HTTP responder and dummy credentials. The backend check was disabled for this fixture. Native daemon, live wallet, backend preflight, actual mining and block production were outside scope.
