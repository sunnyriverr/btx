# FastStart manifest header wait deadline

Compared source release `77dc086c46f13b66af9fdc5a4430f3fb6d64e494` against `ccede252dbf0687c8602653a845ba4a07c96b814` on macOS ARM64 with Python 3.11.14. Run `python3 -B test/util/btx_faststart_test.py -v` from each tree with the identical regression and test clock fixture on both.

- [Stock](stock.log) passed 23 of 24 methods. One new method failed in two late-response subtests. The height-only probe accepted a response after the one-second wait. In the exact-anchor case, each child delay was shorter than one second but together they exceeded the shared wait. Stock accepted that response too.
- [Fixed](candidate.log) passed 24 of 24. Both slow cases now raise the manifest-header timeout. Timely height and exact-anchor successes and the existing retry and timeout controls passed.
- Child processes were disposable Python stand-ins for the CLI. No live RPC, daemon startup, snapshot download or activation, native Windows or other platform was exercised.
