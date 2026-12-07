# faststart: reuse a verified snapshot after bootstrap interruption

Base `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `7abb6f2104dd8d056bff53b24b2b77c5a1027090`.

macOS ARM64 with Python 3.9.6, real local files and simulated BTX RPCs. The original command downloaded successfully and preserved the bytes after a header timeout, then failed to reopen the unavailable source. On the patch, the same retry reused the verified bytes, reached the header check and loaded once. Wrong cached bytes, missing digest and corrupt refresh controls passed. The FastStart and installer utility suites passed 27 and 38 tests.

Run test/util/btx_faststart_test.py for the two named matched cases, then run it and test/util/btx_agent_setup_test.py in full for controls.

The paired bootstrap case used a local manifest with an explicit file URL. Live network downloads, native loadtxoutset, background validation and a separate direct-URL cache-hit run were outside scope.

- [before-matched.log](before-matched.log)
- [after.log](after.log)
- [faststart-suite.log](faststart-suite.log)
- [installer-suite.log](installer-suite.log)
