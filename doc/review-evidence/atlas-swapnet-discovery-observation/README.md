# atlas: report native discovery state in an empty SwapNet market

Stock `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. Tested candidate `04ad8e8f83490071ecb9d3f5b88bf7c3ebbe6be5`.

Same macOS arm64 Atlas tests: 2/6 stock, 6/6 fixed. The archived observe and recovery records now yield distinct accurate captions. An in-place read failure and a missing field report unknown. Read failure and ordinary active controls passed. All 270 candidate source tests passed. The combined SwapNet source views and checks with #1099 and #1105 passed 52/52 in an isolated tree.

`BTX_SWAPNET_OBSERVATIONS=/path/to/native-observations.json node --test gui/atlas/tests/swapnet-discovery-observation.test.mjs` replays the same focused test against this candidate or the pinned stock tree with the identical test copied in. The selected fields come from Session 1’s earlier stock v0.34.18 CPU archive `12d49e6a57db4233223b1e1587ab4bb709ec5969` in [#1101](https://github.com/btxchain/btx/pull/1101). The fixture records the source hashes and reuses readiness participation, which the mode RPC also returns. The existing public native readback is separate from this view test. Composition includes the explicitly reconciled overlapping view lines from #1099 and #1105.

Focused and adjacent view tests use Node and native-shaped responses on macOS arm64. No packaged Atlas session, new node run, live RPC timing, native actions or swaps.

- [Stock results](stock.log)
- [Candidate results](candidate.log)
- [Candidate source suite](source-suite.log)
- [Composition results](composition.log)
- [Reused observation fixture and input hashes](native-observations.json)
