# atlas: scope selected coins to their wallet connection

The stock tree is `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. The tested product tree is `077991f9c7b1e1d29da37fba677929751f4725c2`.

macOS arm64, Node 24. The same four Atlas view tests passed 1/4 on stock and 4/4 after. The second wallet and a fresh connection no longer inherited inputs. A delayed list stayed out of the new view, and the same-wallet selection still reached the unsigned draft. All 268 Atlas source tests and eight composition checks with #1082 passed.

Run `node --test gui/atlas/tests/wallet-coin-selection-navigation.test.mjs` on a clean candidate, then copy the identical test to the pinned base and run it there. The fixture captures the real view’s unsigned request before native execution.

Scope excluded packaged Atlas, native wallet RPC execution, PSBT creation, signing or broadcast.

## Retained results and recipe

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [source-suite.log](source-suite.log)
- [composition.log](composition.log)
