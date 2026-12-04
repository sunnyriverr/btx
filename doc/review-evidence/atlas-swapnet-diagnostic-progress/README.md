# atlas: display completed SwapNet diagnostics during a slow read

Stock `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. Tested candidate `ea4fb5d6988bb7d093411e7209dedabb6749bde7`.

Same macOS arm64 Atlas tests: 1/3 stock, 3/3 fixed. Earlier completed panels were visible while a later call was held. The last-call failure remained visible, the order stayed serial and healthy refresh still worked. All 267 candidate source tests passed. The combined SwapNet source views and checks with #1099 and #1105 passed 52/52 in an isolated tree.

`BTX_SWAPNET_OBSERVATIONS=/path/to/native-observations.json node --test gui/atlas/tests/swapnet-diagnostic-progress.test.mjs` replays the same focused test against this candidate or the pinned stock tree with the identical test copied in. The selected fields come from Session 1’s earlier stock v0.34.18 CPU archive `12d49e6a57db4233223b1e1587ab4bb709ec5969` in [#1101](https://github.com/btxchain/btx/pull/1101). The fixture records the source hashes and reuses readiness participation, which the mode RPC also returns. The existing public native readback is separate from this view test. Composition includes the explicitly reconciled overlapping view lines from #1099 and #1105.

Focused and adjacent view tests use Node and native-shaped responses on macOS arm64. No packaged Atlas session, new node run, live RPC timing, native actions or swaps.

- [Stock results](stock.log)
- [Candidate results](candidate.log)
- [Candidate source suite](source-suite.log)
- [Composition results](composition.log)
- [Reused observation fixture and input hashes](native-observations.json)
