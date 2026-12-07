# swapnet: start qualification labs on builds without ModelNet

Base `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `2469fd7d8875b2ecdf4e8011b42a85b15ba9ca52`.

macOS ARM64 with a hash-verified ModelNet-free daemon and CLI at 6cec2975, whose option registration is unchanged at 1ad5770a. Both stock commands failed at option parsing. Both patched commands reached height-zero regtest RPC, the same blank wallet reopened and both shut down cleanly. The probe replaced daemonization with foreground supervision. The utility suite passed 28 stock and 30 patched tests, including simulated ModelNet-enabled help.

Run native-probe.py with the pinned source checkout plus the same retained btxd and btx-cli. From contrib/swapnet run python -B -m pytest -q -p no:cacheprovider tests/test_qualification_lab.py with the source on PYTHONPATH.

Native execution covered one BTX side on loopback. The foreign node, funded settlement, a native ModelNet-enabled daemon and other platforms were outside this check.

- [native-probe.py](native-probe.py)
- [before.log](before.log)
- [after.log](after.log)
- [controls-stock.log](controls-stock.log)
- [controls-source.log](controls-source.log)
