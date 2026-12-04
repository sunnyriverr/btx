# Release bundle directory handoff

Both release cutters used the checkout as the effective base for a relative
`--bundle-dir` passed to the collector and dry-run publisher. The smoke installer
and final summary interpreted the same value relative to the operator's current
directory. Resolve this output once in each release cutter.

On macOS 26.7.3 ARM64, run `python3 handoff.py PATH_TO_BTX_CHECKOUT` with the
original checkout at `77dc086c46f13b66af9fdc5a4430f3fb6d64e494` and with the
candidate. The test launches the two real release CLI entry points from separate
disposable working directories. Temporary child commands stand in for packaging,
verification, collection, GitHub dry-run, and FastStart. They write the bundle
manifest and a dummy archive, then both consumers independently check its SHA-256.
No release is signed or uploaded. [Fixture](handoff.py)

The two stock relative cases wrote their manifests in the checkout, passed the
dry-run there and failed at smoke install. Both stock absolute controls passed.
With the patch, all four cases staged the bundle at the caller's requested path.
The collector and both consumers agreed on the archive bytes, and the final summary
identified that directory. [Original run](stock.log) · [Candidate run](candidate.log)

The same two maintained relative-path assertions failed on the original modules.
All seven Guix wrapper tests and four local wrapper tests passed with the change.
Run `python3 test/util/cut_release_test.py -v` and
`python3 test/util/cut_local_release_test.py -v`. The stock assertion log
normalizes temporary paths. [Original focused tests](stock-tests.log) ·
[Candidate unit suites](suites.log)

This qualifies the directory handoff and command construction. It does not qualify
release builds, signing, network access, GitHub upload or a native installer run.
