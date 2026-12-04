# swapnet: bound SDK polling sleeps by the remaining wait

Release source `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. Candidate `4683b085cc80777f0e18b6d67f152302d5f251bc`.

macOS ARM, Python 3.12, virtual monotonic clock and simulated RPC. Four of seven tests failed on stock. With 0.125 seconds left, quote and wait requested 1 and 2 seconds respectively on stock, and 0.125 seconds each after the fix. Both skipped sleep after an over-budget read. All seven passed, including ordinary intervals, sorted quotes and a terminal swap.

From contrib/swapnet run python -m unittest discover -v -s tests -p test_client_poll_deadlines.py. To compare stock, copy the same new test file onto the base.

No deadline was tested for an in-flight network request. Native nodes, real network latency, settlement and the full suite were outside this check.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [composition.log](composition.log)
