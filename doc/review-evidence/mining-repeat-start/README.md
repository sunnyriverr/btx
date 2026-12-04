# Repeating the live-mining launcher

Tested candidate: `4b018ea614eeddfbb46af5bc105b5d89cffbda1c`.

Compared stock source at `77dc086c46f13b66af9fdc5a4430f3fb6d64e494` with the ordering fix on macOS ARM64. The same tracked launcher-provisioning test was applied in both checkouts.

- [Stock](stock-focused.log) exited 1. The launcher reported that its supervisor was already running, but called the fixture wallet twice and replaced the address file with the newly returned address.
- [Candidate](candidate-focused.log) exited 0. The launcher reported the same running supervisor, called the fixture wallet zero times, and preserved the PID and address files.
- Fresh foreground startup triggered exactly one mock wallet check and one address request on each revision. The unmodified shell supervisor then used the provisioned address in its mock generation call.

With the added test in each checkout, run `/bin/bash contrib/mining/test-live-mining-loop-health.sh --launcher-provisioning-only`. The test uses disposable paths, a fake CLI, and its own shell PID to make the existing liveness check succeed. It exercises the real launcher and the fresh foreground supervisor path. No real wallet, daemon, mining, or network access was used. The complete health harness and native mining were outside this comparison.
