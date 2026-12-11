# Draft upload qualification

Base `328acef6e3d9cfd8607e89fe70be5206a9720ee4`. Candidate `85060299bd4cf82d7344e57062f938e9a0369c2e`.

On macOS arm64 with CPython 3.12.12, the same HTTP-contract fixture failed on stock for a fresh draft and an interrupted-upload retry. The patch completed both, reusing the original draft and replacing its existing asset on retry. All 34 publisher tests and 13 adjacent release-script tests passed. Mismatched assets and a pre-existing public release still blocked publication.

Copy the proposed regression to the stock test tree and run `python3.12 test/util/publish_github_release_test.py -v PublishGitHubReleaseTest.test_public_publish_reads_back_unpublished_draft_and_reuses_it_on_retry` on both revisions. Run the complete publisher test and both `cut_release_test.py` and `cut_local_release_test.py` for adjacent controls.

The API contract comes from [tag lookup](https://docs.github.com/en/rest/releases/releases#get-a-release-by-tag-name), [release listing](https://docs.github.com/en/rest/releases/releases#list-releases) and [GitHub CLI draft lookup](https://github.com/cli/cli/blob/trunk/pkg/cmd/release/shared/fetch.go).

## Test logs

- [stock-test.log](stock-test.log)
- [stock-controls.log](stock-controls.log)
- [candidate-matched.log](candidate-matched.log)
- [candidate-test.log](candidate-test.log)
- [candidate-cut-release.log](candidate-cut-release.log)
- [candidate-cut-local.log](candidate-cut-local.log)

## Limits

HTTP responses and the signer were simulated. No live GitHub release was created, edited or published and no real signing material or release archives were used.
