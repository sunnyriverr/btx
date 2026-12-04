# Atlas observations on initial navigation

Compared released source line `77dc086c46f13b66af9fdc5a4430f3fb6d64e494` with `3b038ae97881b96760bdacf9cc21c5ec63680b28` on macOS ARM64, Node 24.13.0. The same added tests were applied to both. Install-free fixture covers a DOM with attachment state and a simulated read-only adapter.

- [Stock focused](stock-focused.log) 5/9. Mining, Compute, Swarms and Economy made zero reads on construction and remained empty after mounting. [Fixed focused](candidate-focused.log) 9/9. All four automatically requested their expected methods and rendered their panels. Removal before the scheduled load, same-turn manual refresh and existing stale-response behavior passed.
- [Stock suite](stock-suite.log) 266/270 and [fixed suite](candidate-suite.log) 270/270, zero skips. Only the four initial-load regressions failed on stock. [Candidate static check](candidate-static.log) passed.
- From `gui/atlas`, run `node --test --test-reporter=tap tests/observations-refresh-help.test.mjs` and `node --test --test-reporter=tap tests/*.test.mjs`. Node fixture, no packaged desktop, native bridge, live node or wallet was used.
