# atlas: keep loaded SwapNet wallet choices across tab changes

Release source `e9efdc52013879524c12dd68edcfbd7237255405`. Candidate `7bbdbf1c45dd01f6b85d7725a62bbb8ee98ce7d1`.

macOS ARM, Node 24, production renderer with a controlled bridge. The identical navigation suite went from 8/11 to 11/11. After a delayed list, the Quotes input remained intact and selecting the second wallet routed the next market read to it. Normal single-wallet startup and stale-view controls passed. All 66 SwapNet renderer tests passed. The combined renderer run with [#1129](https://github.com/btxchain/btx/pull/1129) passed all 69 tests.

From gui/atlas run node --test tests/swapnet-refresh-navigation.test.mjs. For the stock comparison copy the same test file onto the base. Run node --test tests/swapnet*.test.mjs for adjacent controls.

No packaged desktop session, native wallet RPC, signing or settlement. The test holds and releases the bridge response deterministically.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [adjacent.log](adjacent.log)
- [independent.log](independent.log)
- [neighbors.log](neighbors.log)
