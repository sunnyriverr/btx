# Atlas Shared inventory evidence

Stock: `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. Tested candidate: `3d6a95786a52bdedfb70dd853c5945e4eb603573`.

macOS arm64 with Node 24 and the real Atlas Models view and Store. The same five tests went from 1/5 on stock to 5/5. The candidate replaces old rows on a new observation, reports failed reads and recovers, and preserves the filter and action controls. All 269 Atlas source tests passed.

Run `node --test gui/atlas/tests/model-shared-observation.test.mjs` against the candidate. For the stock check, copy the identical test to that pinned tree. The fixture uses native-shaped replies, tracks the retained filter and action controls, and checks first read, recovery, source reset and response ordering. It initiates no native operation, does not launch a node or a packaged Atlas application, and does not run a live timer. The full source suite used `node --test gui/atlas/tests/*.test.mjs`.

- [Stock test verdict](stock.log)
- [Candidate test verdict](candidate.log)
- [Full candidate source suite](suite.log)
