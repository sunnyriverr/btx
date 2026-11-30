# Detached launcher PID and health-suite verification

Tested on macOS 26.5.1 ARM64 with Bash 3.2.57, jq, the actual shell launcher/supervisor and a disposable CLI fixture. The original [stock and candidate checks](README.md) cover the relative-path failure. This extension checks the live identity and cleanup of the PID file and the complete shell health fixture on `b82c3eee056a42ff1a2fa33428b025dd703c7566`.

| Check | Result |
| --- | --- |
| Absolute paths, explicit relative paths, and a results directory inferred from a relative datadir | In each case the supervisor observed its own live PID in the expected file. The launcher reported the intended path and the file disappeared after the supervisor exited. |
| Maintained relative-path case | Passed with the actual PID. A diagnostic copy given an incorrect expected PID failed. |
| Entire shell health suite | Passed. The private-peer test now supplies private IPv4 fixture addresses for its existing private-peer assertion. Both the release and the earlier PR stopped on this assertion with documentation addresses. The node's address classifier was untouched. |

From a checkout of the tested PR commit with Bash, jq and Python 3, save [check_launcher_pid.py](check_launcher_pid.py) from this evidence directory. Run the following with an isolated home directory. The shell suite uses simulated node and mining replies.

```sh
test_home=$(mktemp -d)
HOME="$test_home" bash contrib/mining/test-live-mining-loop-health.sh
HOME="$test_home" python3 /path/to/check_launcher_pid.py contrib/mining
```

[Captured results](pid-results.json). Live mining, a connected node, real wallets and native Linux were outside these checks.
