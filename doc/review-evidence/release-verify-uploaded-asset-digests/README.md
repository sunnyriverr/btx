# release: verify staged GitHub asset digests before publishing

Baseline `release-0.34.18` at `e9efdc52013879524c12dd68edcfbd7237255405`.

`python3.11 test/util/publish_github_release_test.py -v`

macOS 26.7.3 ARM64 and CPython 3.11.14. The stock publisher made the fixture public on wrong-digest, missing-digest and same-size changed-file replies. The candidate kept all three drafts unpublished. The matching reply published, and wrong-size and missing-file replies still refused. All 31 test methods passed with zero skips.

- [Stock revision with the regression fixture](before.log)
- [Candidate with the same regression fixture](after.log)

GitHub replies and the signature verifier were simulated. No live upload, signing operation, or release publication was performed.

The stock traceback uses repository-relative paths. Test output otherwise retains the original result.
