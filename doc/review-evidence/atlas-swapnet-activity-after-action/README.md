# atlas: refresh SwapNet activity after a confirmed swap action

Release source `e9efdc52013879524c12dd68edcfbd7237255405`. Candidate `057ef86ab542106e1324ff2903b381fd393d2201`.

macOS ARM, Node 24. The identical navigation suite went from 9/12 to 12/12. On stock the row stayed at `committed` in all three completed-action cases. After the fix it showed the stage from a fresh `listswaps` read. The recovery form kept its contents. Rejected confirmation, receipt export and late completion after a wallet change made no extra Activity read. All 67 SwapNet renderer tests passed; with [#1129](https://github.com/btxchain/btx/pull/1129) and [#1130](https://github.com/btxchain/btx/pull/1130) applied, all 74 passed.

From gui/atlas, run `node --test tests/swapnet-refresh-navigation.test.mjs` followed by `node --test tests/swapnet*.test.mjs`.

The production renderer used a controlled bridge. No packaged desktop, native wallet confirmation, on-chain refund or funded swap was exercised.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [broad.log](broad.log)
- [neighbors.log](neighbors.log)
