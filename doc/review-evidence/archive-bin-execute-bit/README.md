# BTX Linux CPU tar launcher permissions

Source baseline `77dc086c46f13b66af9fdc5a4430f3fb6d64e494` on `release-0.34.18`; candidate `e677639ed27cf26521b20a13c01f78f23e5e6b8e`. Run on macOS ARM64 with Python 3.11.14 using the actual `scripts/release/verify_release_btxd.py --no-launch --archive` entry point. The public v0.34.18 Linux CPU archive (produced at `12d49e6a`) has SHA-256 `2789f335e5a2fe923b611ebe7ff9d5379b62ec7c94dd591097e82236c4ea8e50`.

- The intact archive passed both verifier revisions. Stock also passed the copy with both launcher modes set to `0644`. The candidate refused it and named both paths. [Stock static check](stock-actual.log) · [Candidate static check](candidate-actual.log)
- The comparison independently checked 876 tar member records and 789 regular-file payload hashes. Only the two launcher modes changed. [Member comparison](member-identity.log)
- The identical maintained `VerifyReleaseBtxdTest` and `ArchiveContentGateTest` selection ran 49 test methods. Stock failed the new method in both individual-launcher subtests. Candidate passed 45 and skipped the same four optional legacy archive methods. Complete wrappers and valid direct Linux binary layouts passed both. [Stock tests](stock-tests.log) · [Candidate tests](candidate-tests.log)

Reconstruction inputs are the published CPU tar and one disposable tar rewritten with original metadata and file bytes except `btx-0.34.18/bin/btxd` and `btx-0.34.18/bin/btx-cli` changing from `0755` to `0644`. Run `python3 scripts/release/verify_release_btxd.py --no-launch --archive ARCHIVE` on each input and revision. Run `python3 -B test/util/verify_release_btxd_test.py -v VerifyReleaseBtxdTest ArchiveContentGateTest` with the same added test on stock and candidate. Use an empty fixture home to match the optional legacy archive skips.

The static check used Linux archive bytes without launching either binary, touching a wallet, testing signing, qualifying other architectures or exercising a production release operation. The correction checks regular `bin/btxd` and `bin/btx-cli` tar entries. ZIP permission interpretation and link target policy are out of scope.
