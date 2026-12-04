# Atlas wallet Overview navigation

Base: `release-0.34.18` at `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. macOS arm64, Node 24.13.0, Atlas DOM stub and synthetic read-only RPC replies. No real wallet, native Atlas, balances from a node, signing, or broadcast.

- [Before](stock.log): 2/5 focused cases passed. Stock showed wallet A's balance while wallet B was selected, both during the wait and after B's error. An old A reply replaced the latest A balance after A→B→A. A stale Overview reply and a separate stale error also rendered after switching to Receive.
- [After](candidate.log): 5/5. Changing wallets cleared the previous balance immediately. An active read failure stayed visible, retry refreshed the balance, and stale success/error could not change the current view. A finished balance remained visible through same-wallet tab navigation. The existing History and CSV case still passed.
- [Atlas source suite](suite.log): 268/268 passed. [Source and log digests](MANIFEST.json)

To reconstruct, copy the candidate's `gui/atlas/tests/wallet-overview-navigation.test.mjs` into the baseline checkout. Run `node --test gui/atlas/tests/wallet-overview-navigation.test.mjs gui/atlas/tests/wallet-history-navigation.test.mjs` in both checkouts. Run `node --test gui/atlas/tests/*.test.mjs` in the candidate for the full Atlas source suite. Local workspace paths were normalized in the evidence logs.
