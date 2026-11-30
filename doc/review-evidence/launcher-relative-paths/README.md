# Detached launcher working directory

On macOS ARM64 with Bash 3.2.57, the stock launcher exited 1 for both an explicit relative results directory and one derived from a relative data directory. It opened the log after changing directory. The candidate started the supervisor in both cases, used the selected working directory and recorded the expected fixture reply and log. Absolute paths passed on both versions.

The actual launcher and its shell supervisor ran with a disposable CLI fixture. The shell fixture sets a Linux x86-64 test profile. No live mining, wallet, connected daemon or Linux execution was exercised.

## Replay

Use a clean checkout of btxchain/btx at 12d49e6a57db4233223b1e1587ab4bb709ec5969. Set EVIDENCE to the absolute path of this evidence directory. Run from the checkout root with Python 3 and Bash available.

```sh
python3 "$EVIDENCE/check_launcher.py" contrib/mining
# Baseline exits 1. See before.json for all three cases.
git apply "$EVIDENCE/change.patch"
python3 "$EVIDENCE/check_launcher.py" contrib/mining
python3 "$EVIDENCE/check_maintained_launcher.py" contrib/mining contrib/mining/test-live-mining-loop-health.sh
```

The two candidate commands exit 0. See after.json for the comparison. The focused recipe was replayed using clean pinned copies of all three scripts before publication. The full upstream health suite was outside this check.
