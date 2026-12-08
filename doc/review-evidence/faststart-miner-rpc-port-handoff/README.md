# faststart: keep the selected RPC port through miner startup

Release source `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `ff1d5bb5db1b11aed20907a10ca54b69c3f86b87`.

macOS ARM64, Python 3.9.6. The same local checksummed archive fixture reached bootstrap on stock, then omitted the daemon-only or CLI-selected port at readiness. Both cases reach readiness and hand the intended port to the supervisor after the fix. The healthy default, explicit mining override ordering, and startup ordering were preserved. All 39 installer tests passed. The matched tests used `8dc361b2`; affected source and existing tests were byte-identical on the publication base.

Run `python3 test/util/btx_agent_setup_test.py -v` with identical tests on each version. The archive and checksum logic use disposable local files. Daemon, readiness and supervisor responses use test commands.

No live node, production launch, mining, network transfer, official package, or full repository suite.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
