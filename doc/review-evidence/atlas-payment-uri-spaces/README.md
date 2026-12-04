# Atlas payment URI spaces

Tested candidate: `17a5ed3929bdb4441fe6c06187050a34c82f0b1b`.

Pinned source `btxchain/btx` `release-0.34.18` at `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. macOS ARM64, Node 24.13.0, CPython 3.11.14 and Qt Core 6.8.3. All 257 Atlas source inputs matched baseline Git blobs before the same added tests were overlaid on both source trees.

- [Stock Qt read](stock-qt.log) · [Candidate Qt read](candidate-qt.log). The actual Atlas URI producer was fed directly to Qt Core `QUrlQuery.queryItems()`, the API called by BTX Qt’s payment URI reader. Stock exposed the literal plus signs written in place of spaces. The candidate preserved the intended label and message. The disposable address and one-atom amount matched in both runs. Literal plus was still written as `%2B` and legacy Atlas form-encoded input still parsed in Atlas.
- [Stock core suite](stock-core.log) · [Candidate core suite](candidate-core.log). 70/71 passed on stock and 71/71 on the candidate. The only failing stock case required percent-encoded spaces in the copied URI.
- [Stock Atlas suite](stock-suite.log) · [Candidate Atlas suite](candidate-suite.log). 265/266 passed on stock and 266/266 on the candidate. Zero skips on both.

The [Qt Core harness](qt-payment-uri.py) expects the source tree as its sole argument. Supply the two [hash-pinned Qt Python packages](qt-dependencies.txt) in an isolated Python environment, then run `python3 -B qt-payment-uri.py TREE` once per tree. This uses Qt Core, with no packaged BTX Qt application, OS payment link activation, QR scanning, wallet reads or transaction activity.

Reproduce the source tests from `gui/atlas` with `node --test --test-reporter=tap tests/core.test.mjs` and `node --test --test-reporter=tap tests/*.test.mjs`. Use the same regression test file in both trees. The producer-only change does not change Atlas read compatibility or BTX Qt’s treatment of a literal plus. [Qt query encoding rules](https://doc.qt.io/qt-6/qurlquery.html#handling-of-spaces-and-plus)
