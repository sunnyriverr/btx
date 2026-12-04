# atlas: prepare a maker mandate before setting prices

Release source `e9efdc52013879524c12dd68edcfbd7237255405`. Candidate `5978591171bd6665caa3df4fc048482dff89e738`.

macOS ARM, Node 24.13.0, production renderer with a controlled bridge. The identical tests went from 2/3 to 3/3. The candidate prepared the expected request in the selected wallet, waited for confirmation and displayed the returned ID. Invalid limits still blocked the mandate and missing prices still blocked market preparation. All 65 renderer tests passed, and all 77 passed with #1129, #1130 and #1137 applied.

From the repository root run `node --test gui/atlas/tests/swapnet-maker-mandate.test.mjs`. See the logs for the wider SwapNet renderer tests.

No packaged Atlas, native authorization, wallet persistence, chain connection or funded trade was exercised.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [broad.log](broad.log)
- [neighbors.log](neighbors.log)
