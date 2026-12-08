# release: reject Linux archives with mismatched ELF architecture

Base `9bd47ea80070612eda68f838e0b680f0ac579592`. Candidate `5db04f3b1606796fdc405fe300e82eafc9c3908d`.

macOS ARM64, Python 3.12. A matched synthetic collector run went from 2/4 to 4/4. Stock staged both x86-64 CPU and CUDA 12 archives with a same-version AArch64 wallet tool. The patch refused both before staging and preserved matching x86-64 and AArch64 archives. The archive and manifest suites passed 52 tests with two optional archive skips, including reverse mismatch and Windows controls.

From the candidate tree, run `python3.12 -B -m unittest discover -s test/util -p 'verify_release_btxd_test.py'` and `python3.12 -B -m unittest discover -s test/util -p 'release_bundle_manifest_test.py'`. The paired collector fixture compared identical daemon and CLI versions and used static inspection only.

Synthetic archives only. No packaged executable or GPU workload launched, no published archive was checked for this mismatch, and nothing was uploaded through the release publisher.

- [before.log](before.log)
- [after.log](after.log)
- [controls-stock.log](controls-stock.log)
- [controls.log](controls.log)
