# atlas: retry incomplete recent blocks at the same tip

**Stock:** Both temporary read errors persisted on the next unchanged tip observation. Three existing tip-update and cache cases passed.

**Candidate:** Temporary block-hash and block-detail failures both recovered on the next fresh unchanged-tip observation after the failure. All five tests passed. Same-height replacement and advancing height refresh the list. An unchanged successful tip stays cached, and a non-poll redraw adds no reads.

On macOS ARM64 with Node 24.13.0, use the Atlas source at `1ad5770a6ad1002077295622e8663552e76e2d19` and overlay only `tests/network-tip-refresh.test.mjs` from candidate `b52170af176bc72623bb258ac8e44679323eaa0c` for the stock run. Use the full candidate for the second run. In each source's `gui/atlas`, run `node --test tests/network-tip-refresh.test.mjs`. All 268 tracked Atlas base paths matched the retained source. With both patches applied, `npm test` passed 344 tests and `npm run check` passed 13 static checks.

The matched tests use a controlled DOM and simulated read replies. Native Atlas, a live node, other operating systems and packaged installs were outside this run.

[Stock](stock.txt) · [Candidate](candidate.txt) · [Combined suite and static checks](composition.txt)
