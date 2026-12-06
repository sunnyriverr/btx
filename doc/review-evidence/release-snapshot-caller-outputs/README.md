# release: resolve generated snapshot outputs from the caller

Release source `6cec29758fc9388515a1fa90d6c9cd4992d5aae9`. Candidate `09c3d9c2679cb5d7fd0738248b70b6bcd7e7abbd`.

macOS ARM64, Python 3.9.6. The same release-cutter regression produced three wrong-directory assertions on stock. With the fix, a subprocess stand-in wrote all three files to the requested caller directory and the collector arguments pointed to the same files. Absolute and default controls passed on both. The full cutter suite passed 8/8 and the adjacent local cutter suite passed 6/6.

Run `python3 test/util/cut_release_test.py -v` and `python3 test/util/cut_local_release_test.py -v` from the checkout root. To see the stock failure use the candidate `cut_release_test.py` on stock and run `python3 test/util/cut_release_test.py -v CutReleaseTest.test_main_generates_snapshot_in_requested_output_locations`.

The child wrote fixture text files. No actual snapshot generation, network, Guix build, archive upload or release was run.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [broader.log](broader.log)
