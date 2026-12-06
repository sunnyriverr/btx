# release: keep the bundle retryable after a signing failure

Base `885438bafbb1b8d942ccb13bd8d5da8378be6fe7`. Candidate `ef45d48b7f4f27df5df6f92dae3272bdc57203d3`.

macOS ARM64 with Python 3.9.6. A dummy signer wrote a partial signature and exited. Stock left four files behind and refused the same-path retry. The candidate reported the signer error with an empty destination, then retried successfully on the same inputs and verified archive, manifest, checksum and signature contents. Both stock healthy signature controls passed. All 23 collector, 7 cut and 31 publisher tests passed on the candidate.

Run the same test_retry_collection_after_signer_failure case in test/util/release_bundle_manifest_test.py on both sources. Use its full suite and the adjacent cut and publisher suites for controls.

Real GPG, release upload and nonstandard output filename paths are outside this run. The standalone signer has a separate stock interface failure addressed by #1190.

- [before-final.log](before-final.log)
- [after.log](after.log)
- [stock-healthy.log](stock-healthy.log)
- [collector-suite.log](collector-suite.log)
- [cut-suite.log](cut-suite.log)
- [publisher-suite.log](publisher-suite.log)
- [signer-baseline.log](signer-baseline.log)
- [signer-suite.log](signer-suite.log)
