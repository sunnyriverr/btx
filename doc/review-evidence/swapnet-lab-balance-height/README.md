# swapnet: reconcile lab balances at the scanned block height

Base `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `5180777a5356778052747bf7451004dd04faf179`.

macOS ARM64, Python 3.11.14, deterministic local RPC fixtures. Stock failed both ETH and BSC advanced-tip cases after mixing a 100-atom later transfer into the report. Candidate passed both and read all balances at the scanned height. A one-atom discrepancy still failed and missing receipt status still refused. Adjacent tests passed 44 cases and 15 subtests. An isolated composition with #1261 passed 46 cases and 15 subtests.

From contrib/swapnet with source on PYTHONPATH, run python -B -m pytest -p no:cacheprovider tests/test_qualification_lab.py. The paired advanced-tip selection and adjacent qualification commands are in the logs.

Real Anvil, chain reorgs, native funded settlement and production nodes are outside this fixture.

- [before.log](before.log)
- [after.log](after.log)
- [adjacent.log](adjacent.log)
- [composition.log](composition.log)
- [stock-controls.log](stock-controls.log)
