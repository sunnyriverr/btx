# modelnet: resolve watch-scan directories from the CLI caller

Release source `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `4a2c9fe0a88c152d41806f530ca4655403e3c780`.

Mac ARM64, Python 3.9.6. The same five tests went from 3/5 to 5/5 through the real CLI and a scratch Unix-socket helper fixture. Stock missed one directory and selected the wrong one in the other case. Both now select the caller’s files. Absolute, omitted and empty cases passed. The broader CLI suite passed 24 cases. The isolated composition with #1179, #1256 and #1257 passed 45.

Run `python3 test/util/modelnet_cli_watch_scan_test.py -v`. Copy just that test to the base tree for comparison.

A controlled helper fixture handled directory lookup. This run did not use the native helper, import a model or run a packaged build.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [broader.log](broader.log)
- [composition.log](composition.log)
