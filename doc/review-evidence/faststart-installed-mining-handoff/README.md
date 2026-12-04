# FastStart standalone mining helper selection

A standalone copy of the installer can use the verified archive's FastStart
script, then choose a nonexistent supervisor start path beside the installer.
The fix prefers a matched start/stop pair beside the installed daemon and keeps
a complete checkout pair as a fallback. A requested supervisor with no complete
pair is refused before bootstrap. A bootstrap-only miner preset can still run.

On macOS 26.7.3 ARM64, run `python3 test/util/btx_agent_setup_test.py -v`.
The focused script-only unit test failed on the original `77dc086c` installer at
the missing start script. The candidate passes all 37 tests, including the
standalone and incomplete pairs, existing checkout fallback, and readiness
check. [Original fixture](stock.log) · [Candidate unit suite](suite.log)

The paired archive control uses the actual published Linux CPU prerelease at
`12d49e6a57db4233223b1e1587ab4bb709ec5969`. Both versions extract it, but only
the candidate selects the archive's start and stop helpers. Their bytes match
the corresponding archive members. Bootstrap, readiness and supervisor execution
are simulated, so the test checks the path and order of the calls. The installer
verified the archive through the local test manifest and SHA-256. The synthetic
snapshot manifest was never loaded. [Archive control](archive-control.py) · [Archive results](archive.log)

The control command is `python3 archive-control.py STOCK_SETUP CANDIDATE_SETUP LINUX_CPU_ARCHIVE`.
Use the original and patched installer paths and the exact released CPU archive.
No daemon, wallet, miner, mining network, signing or Windows shell behavior was
tested.
