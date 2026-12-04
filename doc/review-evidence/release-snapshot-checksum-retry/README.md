# Retry after a snapshot checksum mismatch

The collector at `77dc086c46f13b66af9fdc5a4430f3fb6d64e494` rejects a stale
snapshot manifest after it has copied the platform archive. Retrying the same
directory with the corrected manifest then fails the nonempty-output guard.

The candidate enumerates and validates platform sources first, then validates
and stages the snapshot pair before copying the archives. A checksum mismatch
still refuses collection but leaves a fresh output directory empty. Correcting
the hash permits collection on that same path. Existing checksum formats,
digestless legacy manifests and the nonempty-output guard are preserved. This
is limited to the checksum preflight, not an atomic guarantee for every later
staging error.

On macOS 26.7.3 ARM64 run
`python3 test/util/release_bundle_manifest_test.py -v`. The new same-directory
test failed before the fix and the complete candidate suite passed 21 tests.
[Original regression](stock.log) · [Candidate tests](suite.log)

The real original and candidate collector commands also ran in a saved offline
Ubuntu 24.04.5 x86-64 guest under Rosetta. They used the exact published
`12d49e6a` CPU archive and inert synthetic snapshot content. The original
copied the archive on mismatch and blocked the corrected retry. The candidate
left the fresh directory empty, then staged the corrected bundle in the same
directory. The staged archive and snapshot matched the generated SHA-256 checksums,
and the guest exited zero. [Offline guest runner](linux-collector.py) · [Linux result](linux.log)

No snapshot was loaded, no signing or upload occurred, and the full release
platform matrix was outside this check.
