# Bounty evidence producer and checker

On macOS ARM64 using Python 3.9.6, commit `0b3a5d9b4e420db3da5ba7e633ffc1d071f94ba2` produced an episode that cited a missing file for an external log. The producer returned 0 and overwrote an existing episode. The checker returned 1 and preserved the matrix. On `363e2817f6c1cf0c1aa07c63cf7df3f456d858e1` the producer returned 1 with instructions to stage the log inside the checkout. The original episode, matrix and input bytes survived. A similarly named sibling directory gets the same diagnostic.

Copying the identical synthetic input into the checkout and running both commands returned 0/0. Every emitted row referenced the real checkout-relative name and its SHA-256. `BOUNTY-RELEASE-008` became PASS in the fixture. Altering or removing the log made the checker return 1 and preserved the matrix byte-for-byte. These last two controls passed on the prior PR head too. [Observed CLI results](outcomes.jsonl) · [Candidate test output](after.log)

### Replay on disposable checkouts

The test creates its own temporary checkout layout. It invokes the actual producer and checker with a one-line synthetic success marker and a copy of the shipped matrix. It does not run a native bounty or qualify a release. Move between the two revisions in a disposable worktree and use the same test file on both.

```sh
git checkout --detach 0b3a5d9b4e420db3da5ba7e633ffc1d071f94ba2
git show 363e2817f6c1cf0c1aa07c63cf7df3f456d858e1:contrib/modelnet/bounty/tests/test_fill_matrix.py > contrib/modelnet/bounty/tests/test_fill_matrix.py
python3 contrib/modelnet/bounty/tests/test_fill_matrix.py -v
git restore contrib/modelnet/bounty/tests/test_fill_matrix.py
git checkout --detach 363e2817f6c1cf0c1aa07c63cf7df3f456d858e1
python3 contrib/modelnet/bounty/tests/test_fill_matrix.py -v
```

The first run reports two failing external-path subtests and the original log-binding case passes. On the candidate both test methods pass.
