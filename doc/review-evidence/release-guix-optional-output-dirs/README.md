# release: stage required Guix outputs without optional builds

Release source `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `c8edc77ed8e2d9b8c341e1554e3f1b1246714261`.

Mac ARM64. The identical 12-test suite hit five expected staging errors on stock. All 12 passed with the fix on Python 3.12 and 3.9, including the required-only case and missing-required and explicit-selection controls. The broader release suites passed 65 tests. The staged cutter also passed 13 tests with the separate #1180 snapshot patch applied.

Run `python3 test/util/cut_release_test.py -v`. Copy the same test file to the base tree for the stock run.

The tests used scratch archive fixtures and simulated external commands. A real Guix build, signed archive verification and GitHub release upload were outside this run.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [broader.log](broader.log)
- [composition.log](composition.log)
