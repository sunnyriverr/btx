# modelnet: resolve local get share cards from the CLI caller

Release source `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `0c7ccbd219aa67f20f13fb34c753ec5ac8ce7ed3`.

Mac ARM64, Python 3.9.6. The same tests went from 4/6 to 6/6 through the real CLI and a scratch Unix-socket helper fixture. Stock could not resolve the documented relative card and selected a different same-named fixture card. Both candidate calls selected the supplied caller file. Direct references, absolute card, requested mode and the existing guards passed. The 31-test CLI suite passed with both changes and #1179 applied.

Run `python3 test/util/modelnet_cli_get_test.py -v`. For stock copy only that test onto the base and run the same command.

The socket server modeled the native helper’s working-directory lookup. No native daemon, actual model transfer, spending or packaged client ran.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [broader.log](broader.log)
- [composition.log](composition.log)
