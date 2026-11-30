# modelnet: verify passing bounty matrix evidence against its cited log

Baseline release-0.34.18 at `12d49e6a57db4233223b1e1587ab4bb709ec5969`. Candidate `0b3a5d9b4e420db3da5ba7e633ffc1d071f94ba2`. macOS ARM64, Python 3.9.6. The shipped evidence requirements and original reconciliation workflow are Numair’s.

On stock, a missing log, a changed digest and a missing digest each returned success. The patch refused all three without changing any existing CSV bytes, including when an earlier row in the same submission was valid. A matching log recorded its row and preserved the unrelated unrun row. The test uses the real CLI, JSON, CSV and filesystem. A disposable copy of the original nine-row evidence JSON also reconciled against its unchanged shipped log.

To replay, check out the candidate head and run `python3 contrib/modelnet/bounty/tests/test_fill_matrix.py -v`. In a disposable checkout at the baseline, copy only that same test file into its original location and run the identical command. No external service or dependencies are required.

[Before](before.log) · [After](after.log). Limits: Native bounty execution, custody, release qualification and the truth of claims made inside a log. A matching digest verifies the cited bytes.
