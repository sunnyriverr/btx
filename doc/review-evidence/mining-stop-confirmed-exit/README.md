# mining: keep the supervisor record when stop cannot be confirmed

Release source `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `61d42d0176d372d06cdb51f41f9b73ba4494dfd5`.

macOS ARM64 Bash 3.2 with the real wrapper, a disposable PID file and in-shell stand-ins for process checks and timing. With the tracked process still present after both waits, stock exited zero, printed success and deleted the record. Candidate exited one, retained the exact record and reported the unconfirmed stop. Successful normal and escalated exits, exit at the final boundary, stale and absent record controls passed. All three maintained tests passed.

Run `python3 test/util/mining_stop_receipt_test.py -v` with the same test on both trees. The harness disables the real Bash kill builtin and supplies no external kill on PATH. It records the same requested sequence without touching an OS process.

No actual signals, mine or daemon process, native Linux, official package run or full suite.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
