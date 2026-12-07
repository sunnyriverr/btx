# atlas: apply observation cadence to the pending poll

**Stock:** Both interval changes used the old pending timeout. The in-flight and stopped-poller cases passed.

**Candidate:** Both 30-to-5 and 5-to-30 second changes took effect on the next read. All four tests passed. Changing Settings during a read did not start another one. Changing Settings while stopped scheduled nothing until the poller was started.

On macOS ARM64 with Node 24.13.0, use the Atlas source at `1ad5770a6ad1002077295622e8663552e76e2d19` and overlay only `tests/polling-preference.test.mjs` from candidate `256d18549bc17130953970da79e7e10aedeea783` for the stock run. Use the full candidate for the second run. In each source's `gui/atlas`, run `node --test tests/polling-preference.test.mjs`. All 268 tracked Atlas base paths matched the retained source. With both patches applied, `npm test` passed 344 tests and `npm run check` passed 13 static checks.

The matched tests use a controlled DOM and a simulated clock. Native Atlas, a live node, other operating systems and packaged installs were outside this run.

[Stock](stock.txt) · [Candidate](candidate.txt) · [Combined suite and static checks](composition.txt)
