# Atlas Recent blocks refresh

Base `e9efdc52013879524c12dd68edcfbd7237255405`, `release-0.34.18`. macOS arm64, Node 24.13.0. From `gui/atlas`, run:

```sh
node --test tests/network-tip-refresh.test.mjs tests/network-qt.test.mjs tests/mempool-history.test.mjs
```

The stock run uses the candidate regression test byte-for-byte against the original Network view. The shipped view listens to native observations. A small DOM fixture returns exact decimal-string heights and 64-character tip hashes, then records calls to the read bridge.

- Stock 13 passed, 1 failed. Replacing the tip at height 1 left the old hash rendered.
- Candidate 14 passed. The replacement hash renders and the old hash disappears. Polling the unchanged tip keeps the count at four calls. Advancing to height 2 still renders both the new block and the previous tip. Eleven existing adjacent tests pass unchanged.

This proves view refresh against simulated observations. No node, actual reorganization, native desktop, or atomic multi-block read was tested.

[Original log](stock.txt) · [Patched log](candidate.txt) · [Source identity](source.txt)
