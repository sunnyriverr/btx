# release: use the current bundle validator result in the signer

Release source `885438bafbb1b8d942ccb13bd8d5da8378be6fe7`. Candidate `fe24d9cbab50940ea91f6648c6610714f25063d8`.

macOS ARM64, Python 3.9.6. Both existing signer tests stopped at the unpacking error on stock (0/2). Both passed with the one-line repair. The success case produced a fixture signature and a bundle accepted by the validator. The mismatch case restored the original manifest and checksum bytes and removed the attempted signature. All 31 publisher tests also passed.

Run `python3 test/util/sign_release_bundle_test.py -v` on the base and candidate. Run `python3 test/util/publish_github_release_test.py -v` for the related suite. The scripts and test inputs matched the exact release tree byte for byte before the candidate edit.

Signing and signature verification used fixtures. No live GPG, release key, archive rebuild, upload or publication of a release ran.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [publisher.log](publisher.log)
