# Atlas SwapNet refresh with a busy status read

The shipped workspace gates its active panel behind all four diagnostic reads. With a scripted `BUSY` error from `getswapreadiness`, stock shows the warning but leaves a known swap at `committed` after the next `listswaps` observation is available. When the same diagnostic fails at startup, stock also skips the public offer list.

The fix waits for the current status reads to settle, shows the diagnostic warning and then refreshes the active panel. The Activity test holds another diagnostic response pending, so it also verifies that the new list read waits until outstanding status reads finish. Both tests keep the warning visible. The resulting Activity panel displays `complete`, and the default market panel shows the fixture maker's public offer. Healthy refresh, delayed reads and navigation controls remain intact.

BTX `release-0.34.18` at `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. macOS 26.7.3 ARM64, Node.js 24.13.0. From `gui/atlas`, ran `node --test --test-reporter=spec tests/swapnet-refresh-navigation.test.mjs` with identical tests on stock and candidate. Stock passed 5/7. Candidate passed 7/7. The existing SwapNet workflow, market and paging suites passed 31/31. No skips.

The tests use the actual workspace with a DOM fixture and scripted native read replies. They do not qualify packaged Atlas, live RPC contention, a native daemon or funded swaps. No change was made to native approval or authority. Existing wallet and navigation fences remain in place, and `auth` still updates only after a successful status batch.

[Stock result](before.public.log) · [Candidate result](after.log) · [31 adjacent tests](adjacent.log)
