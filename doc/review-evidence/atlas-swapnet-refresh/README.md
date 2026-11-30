# SwapNet panel refresh in Atlas

On `release-0.34.18` at `12d49e6a57db4233223b1e1587ab4bb709ec5969`, pressing the SwapNet workspace's Refresh button sent the operator back to Markets from both Swaps & recovery and Verifier setup. The stock view also failed to show a newer activity response, because Refresh left the activity view before updating it. The controls for Markets refresh and navigation during a pending readiness read passed.

The candidate preserves the current panel. Swaps & recovery refreshes the list in place, keeps unsubmitted form inputs, and ignores an older activity reply. Verifier setup retains its unsent field values while readiness updates. The same focused test passed 5/5 on the candidate, and all 240 Atlas JavaScript tests passed. [Stock](stock.log) · [Candidate](candidate.log) · [Atlas suite](atlas-suite.log)

From `gui/atlas`, run `node --test tests/swapnet-refresh-navigation.test.mjs`. The regression drives the real Atlas workspace through the repository DOM harness on macOS arm64 with Node 24.13.0 and controlled read replies. The new fixture does not prepare or execute any operation. The packaged app, native node and live swap settlement were outside this run.
