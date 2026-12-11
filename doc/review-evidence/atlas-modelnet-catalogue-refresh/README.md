# atlas: refresh the open ModelNet Catalogue

Base `328acef6e3d9cfd8607e89fe70be5206a9720ee4`. Candidate `2961dc0dffd9c14e6b3703d4f7cd497e377f3457`.

With Node 24.13.0 and the actual Atlas renderer and Store, the same focused cases went from 2/6 to 6/6. The synthetic post-host observation updates the table and preserves its filter and keyboard focus on the same record after a reorder. Failed and stale reads recover without hiding explicit local or reviewed network searches. The adjacent suite passed 18/18 and the full JavaScript suite passed 366/366 plus 13 static checks.

Run `node --test tests/model-catalogue-observation.test.mjs` from gui/atlas. Use the same candidate test file for the stock comparison. Run `node --test tests/*.test.mjs` and `node tests/static-audit.mjs` on the full source tree for the broader checks.

## Raw results

- [stock-renderer.log](stock-renderer.log)
- [candidate-renderer.log](candidate-renderer.log)
- [candidate-adjacent.log](candidate-adjacent.log)
- [candidate-suite.log](candidate-suite.log)
- [candidate-static.log](candidate-static.log)

## Limits

The renderer harness uses native-shaped observations. Real desktop hosting, actual network searches and packaged Atlas were outside this run.
