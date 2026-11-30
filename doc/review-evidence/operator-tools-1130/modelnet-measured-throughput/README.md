# modelnet: report performance throughput only from measured elapsed time

Baseline release-0.34.18 at `12d49e6a57db4233223b1e1587ab4bb709ec5969`. Candidate `488b543f02afc632b92c43b2f51a1f2921eb164e`. macOS ARM64, Python 3.9.6. The accepted summary fields match Numair’s existing loopback benchmark producer.

Using the real Python CLI, measured 2,048 bytes in 2 seconds yielded 1,024 bytes/s with either one or 120 diagnostic lines. Without a duration those logs yielded null. The JSON summary and its logged equivalent yielded 1,024 bytes/s and an explicit 4-second override yielded 512. Zero-byte, missing and invalid controls also passed.

To replay, check out the candidate head and run `python3 contrib/modelnet/test_perf_v11.py -v`. In a disposable checkout at the baseline, copy only that same test file into its original location and run the identical command. No external service or dependencies are required.

[Before](before.log) · [After](after.log). Limits: A timed live transfer, WAN or GPU performance, independent measurement of operator-supplied values or external consumers of this JSON. No acceptance matrix was changed.
