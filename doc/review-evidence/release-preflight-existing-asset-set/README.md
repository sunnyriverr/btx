# release: preflight obsolete assets on an existing release

Release source `9bd47ea80070612eda68f838e0b680f0ac579592`. Candidate `a3efd6a6aad2cc02dd20bb3bec5c2d7094a3f9ce`.

macOS ARM64 with Python 3.9.6. In both stale-file cases stock mutated the release and uploaded files, then failed the exact-set gate; the prior public release became a draft. Candidate names the obsolete file before any write and preserves both starting states. Reconciled retries succeed and an unapproved recovery still fails. All 32 publisher tests passed.

Run `python3 test/util/publish_github_release_test.py -v` with identical tests on both trees. The local bundle and SHA-256 validation are real. The GitHub API and signature verifier are controlled fixtures. Personal paths in the logs are normalized.

No live GitHub release, real uploads, GPG process, official package, concurrent release mutation, or full repository test suite.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
