# ci: keep same-second local Mac matrix results separate

Release source `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `4b88dfbf19a69f5753a53ab2b05a12b5238b5555`.

Mac ARM64, Bash 3.2 and Python 3.9.6. Two sequential invocations used the same forced timestamp, distinct commits, and a PASS then a FAIL marker target. Stock retained one receipt. The candidate retained both source receipts, summaries and job logs with their original verdicts. The same nine-test suite went from 8/9 to 9/9, including the existing receipt, dirty-source and cleanup controls.

Run `python3 test/util/local_mac_matrix_test.py -v`. Copy the same test file onto the pinned base for the comparison.

The real matrix runner used disposable Git repositories and marker-only targets. No BTX build, real gate workload, hosted Actions, or concurrent stress run was performed.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
