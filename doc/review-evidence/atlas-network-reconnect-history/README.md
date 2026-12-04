# Atlas Network observations after reconnect

On `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`, the production Atlas shell and Connect dialog accepted a first scripted node with 100 received bytes and 12 mempool transactions. After a second connection with 10 bytes and 2 transactions, stock showed both nodes’ samples and no session traffic metric. The fix displayed only the second node’s samples, a 0 B connection baseline and a later 15 B delta. Activity → Network navigation preserved the current session’s data.

macOS 26.7.3 ARM64, Node 24.13.0. From `gui/atlas`, ran `node --test tests/mempool-history.test.mjs tests/network-qt.test.mjs` on each version, and `node --test tests/*.test.mjs` on the candidate. Stock 10 passed and 1 failed. Candidate 11 passed, full suite 265 passed, zero skips. The simulated native responses run through normal UI actions and real render code. Live daemon, OS picker and browser layout are untested.

[Stock verdict](before.log) · [Candidate verdict](after.log) · [Full Atlas JS suite](suite.log)
