# Atlas trusted wallet balance display

**Stock:** Stock labeled the real 20 BTX watch-only amount “Spendable on this node.” It used the same label for the simulated external signer.

**Candidate:** The candidate showed the same amount as Trusted balance, with Watch-only wallet or External signer required as appropriate. The three checks passed. The ordinary wallet retained all exact amounts, and privacy still masked all three metrics.

On macOS ARM64, the retained BTX daemon at `6cec29758fc9388515a1fa90d6c9cd4992d5aae9` produced real watch-only and ordinary descriptor-wallet values in a newly created offline regtest chain. See [producer inputs](producer.json) and [extracted reply fields](node-observation.json). Both wallets returned a positive 20 BTX `mine.trusted` amount; only the ordinary wallet had private keys. The external-signer flag was simulated in the renderer fixture.

Use Node 24.13.0 and the Atlas tree at `1ad5770a6ad1002077295622e8663552e76e2d19`. Overlay only `tests/wallet-balance-status.test.mjs` from `f67246ff60e86bc28c9d47335fa0b23b858297cb` for stock; use the full candidate for the second run. In each `gui/atlas` directory, set `ATLAS_BALANCE_OBSERVATION` to the absolute saved `node-observation.json` path and run `node --test tests/wallet-balance-status.test.mjs`. The candidate passed 341 JavaScript tests and 13 static checks. Composed with #1258 at `397f16706c48c0dde3db504bc619c199dfd1925e`, all 347 tests passed.

The node ran only the disposable fixture. Native Atlas rendering, hardware signing, spending, Legacy wallet balance buckets, packaged installation, and other OSes are outside scope.

[Stock](stock.txt) · [Candidate](candidate.txt) · [Atlas suite](suite.txt) · [Combined with #1258](composition.txt)
