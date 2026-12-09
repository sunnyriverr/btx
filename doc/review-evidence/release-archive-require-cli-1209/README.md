# release: require the CLI launcher in the archive gate

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `5fc10bfe3f3c1415c219614f8f4fdb56520eb939`.

Mac ARM64, Python 3.11.14. The same fixture tarballs passed on stock when the CLI was completely absent or the private binary had no launcher. The patched gate refused both. Direct and wrapped CLI layouts passed. The verifier suite ran 60 tests with 4 skips on the same host. The candidate passed all 56 executed tests.

From the checkout root, run `python3 -B test/util/verify_release_btxd_test.py`. Apply the same regression file to the pinned stock and candidate trees.

Native execution of the synthetic packaged binaries, verification of new public archive bytes, and publishing or signing any archive. Optional historical archive and host checks were skipped where their prerequisites were absent.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
