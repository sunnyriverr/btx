# Release publisher and FastStart checksum agreement

**Decision.** Require the release publisher to reject a bundle when a declared per-asset SHA-256 differs from SHA256SUMS. The old publisher accepted that bundle even though the stock installer refused it. The smallest patch is ready for review.

**Base.** `d442b6829da24f51bc3f58d360f3447abacbee94`. The publisher file on the live [release branch](https://github.com/btxchain/btx/blob/release-0.34.17/scripts/release/publish_github_release.py) matched the tested base blob `591841b6e029953c1e5523089236192fe7b8ea8a` on 29 November 2026. Targeted GitHub searches found no equivalent open PR for the publisher and SHA256SUMS or FastStart and digest. A search for both “manifest” and “checksum” in PR titles also returned no matches. This establishes public overlap to the extent discoverable by those queries.

## Evidence

The runner used the project's synthetic Linux ELF archive fixture on Mac ARM with Python 3.11.14. For each row, the publisher's normal dry run and unmodified FastStart installer read exactly the same files. FastStart installed into an empty directory with startup disabled. The retained archive contains a synthetic daemon and CLI. No real daemon, release credentials, live remote, signature or upload was involved. No shipping archive was damaged or changed. Historical installer refusal and verification of the real corrected archive were reused.

| Input | Publisher before | Publisher after | Stock installer, both runs |
| --- | --- | --- | --- |
| Correct archive and final-manifest checksum, stale digest declared inside manifest | Accepted | Refused | Refused before installation |
| All digests match | Accepted | Accepted | Both binaries installed |
| Matching declared digest in uppercase | Accepted | Accepted | Both binaries installed |
| Optional asset digest omitted | Accepted | Accepted | Both binaries installed |
| Incorrect checksum for the final manifest | Refused | Refused | Refused |
| Incorrect checksum for the archive | Refused | Refused | Refused |

The error names the offending file and conflicting metadata sources. The existing checksum check against the actual files and the runtime archive verification remain in place. The publisher now compares each nonempty declared string using the same case normalization as FastStart. Legacy handling for an omitted digest is preserved.

The maintained regression failed on the original publisher with “ValueError not raised” and passed after the repair. The entire publisher test file passed (30 tests). The two existing focused FastStart tests passed (local release install and checksum mismatch). The generated patch applied to clean base files and reproduced the tested source and test byte-for-byte.

- [Publisher and installer outcomes before](evidence/before-contract.json) and [after](evidence/after-contract.json)
- [Original installer refusal](evidence/before-stale-installer.log), [original publisher acceptance](evidence/before-stale-publisher.log) and [repaired publisher refusal](evidence/after-stale-publisher.log)
- [Failing regression](evidence/regression-before.log), [passing publisher suite](evidence/publisher-suite-after.log) and [focused installer tests](evidence/installer-focused.log)
- [Reusable local fixture driver](check_contract.py)

The result concerns pre-upload validation in the repository's publisher. Manual upload or replacement of assets on GitHub can bypass this script. This evidence establishes an actual failure mode and does not identify the tool responsible for a historical bad release.

Independent internal review traced the normal publisher dry run to the repaired check before upload and compared the actual baseline and candidate receipts for all six cases. The reviewer confirmed compatibility for optional and uppercase digests and found no blocking issue.

To reproduce the comparison, put the driver beside a `source` directory with the checkout at the tested base. Run `python3 check_contract.py before`, apply the PR in that checkout, then run `python3 check_contract.py after`. The fixture uses local files and disables daemon startup.
