# Release archive clean-shutdown verification

On release source `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`, the gate returns `gate-ok` when RPC gets quiet even if the disposable daemon process still runs. It also returns before the same process completes a delayed orderly shutdown. The patch waits for the gate PID file to be removed and the recorded daemon process to disappear.

On macOS 26.7.3 ARM64 use `python3 test/util/verify_archive_clean_start_test.py StartScriptTest.test_rpc_silence_while_daemon_is_alive_fails StartScriptTest.test_waits_for_daemon_after_rpc_stops_answering -v`. Run the candidate test file with the verifier from the original commit, then with the candidate verifier. Both cases failed on the original verifier and passed with the patch. The full candidate file passed 36 tests. [Original verifier](stock.log) · [Candidate focused tests](candidate.log) · [Full candidate suite](suite.log)

In the isolated Ubuntu 24.04.5 x86-64 guest under Rosetta, the same candidate shell payload unpacked the saved Linux CPU prerelease `12d49e6a57db4233223b1e1587ab4bb709ec5969`. It launched regtest with SwapNet enabled and ModelNet disabled. The PID file disappeared, the shutdown log recorded completion and the guest exited zero. Archive and daemon SHA-256 checks passed. [Linux runner](linux-control.py) · [Linux result](linux.log)

The adverse cases use real disposable fixture processes and simulated RPC. The Linux control runs the actual published daemon in the gate's direct shell payload. Outer proot/chroot dispatch and timeout handling are covered by the maintained fixtures in the full suite. This does not retest every target distro or prove a daemon exit code in detached mode.
