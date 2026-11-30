# Keep the bundle directory retryable when platforms are missing

The stock test left release notes in the output after a missing-platform error. The candidate left it empty. Adding the missing archive and retrying at the same path produced the manifest, checksums and expected archive bytes. A further run preserved a pre-existing file. All 20 release bundle manifest tests passed.

## Reproduce

Use the release base `12d49e6a57db4233223b1e1587ab4bb709ec5969` and the candidate `ded06531e4b1f8ece154619d2821bddb97407069` from PR branch `codex/release-bundle-retry` on sunnyriverr/btx. In a disposable checkout of each revision, copy the candidate's regression file into the same path before running the command. On the base, its new regression fails. On the candidate, the command passes.

```sh
python3 test/util/release_bundle_manifest_test.py -v
```

Regression file: `test/util/release_bundle_manifest_test.py`. The observed macOS results are in [results.json](results.json). The retry case uses the existing simulated archive-verifier fixture. No release archives were built or uploaded, and signing and cross-platform execution were outside this check.
