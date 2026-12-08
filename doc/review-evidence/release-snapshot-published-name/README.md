# release: keep generated snapshot names consistent in FastStart bundles

Base `9bd47ea80070612eda68f838e0b680f0ac579592`. Candidate `c2e7d86def2858ce78a2a03acbf6df55542140cd`.

macOS ARM64, Python 3.12.12. Ran the same cutter/generator/staging/FastStart utility regression on stock and candidate. Stock could not resolve the custom filename. Candidate resolved both the custom and default cases and verified the original SHA-256. A wrong digest still failed without retaining a download. All 96 tests in the five candidate utility suites passed.

Regression: python3.12 test/util/cut_release_test.py CutReleaseTest.test_generated_snapshot_downloads_from_staged_manifest -v. Then ran cut_release, generate_assumeutxo, release_bundle_manifest, btx_faststart, and publish_github_release utility suites with -v.

The dumptxoutset response and snapshot bytes were simulated. Staging, file resolution and SHA-256 verification used the production Python utilities. The full cutter CLI, a native snapshot load, signing and release publication were outside the fixture.

- [before.log](before.log)
- [after.log](after.log)
- [controls.log](controls.log)
- [controls-stock.log](controls-stock.log)
