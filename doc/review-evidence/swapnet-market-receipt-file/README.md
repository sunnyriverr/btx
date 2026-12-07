# swapnet: verify saved receipts from the market CLI

Base `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `cd558bb7c40137253956de235caad6fbb9da0e3c`.

macOS ARM64 with Python 3.11. The actual CLI wrote the signed export to disk, sent its exact contents through a fixture RPC adapter and received the same verdict as a wrapped request against the real Python application verifier. Saved bytes stayed unchanged. Bad flags, file shapes and oversized input refused before dispatch. Five modules moved from 2 failed and 22 passed to 24 passed, with 7 subtests passing both times.

Run the matched receipt fixture and the adjacent market CLI and request tests using Python 3.11 with the source on PYTHONPATH. See the linked report for exact modules.

Local fixture used the real Python application and a simulated native RPC boundary. Packaged daemons, settlement and wallet delivery are outside this run.

- [before.log](before.log)
- [after.log](after.log)
