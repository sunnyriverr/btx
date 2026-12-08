# Standalone release signer with real GPG

Ubuntu 24.04 x86-64, GnuPG 2.4.4. Release scripts pinned to `9bd47ea80070612eda68f838e0b680f0ac579592`. The candidate signer was byte-identical to the file from #1190 at `fe24d9cbab50940ea91f6648c6610714f25063d8`. The test verified Git blob hashes and checked that the one validator-unpack line was the only difference.

1. Strict public-release dry run refused the unsigned fixture.
2. Stock signer stopped at the unpacking error before changing any bundle bytes.
3. The candidate signed with a different disposable key, rejected the resulting fingerprint and restored the manifest and checksum bytes. The attempted signature was removed.
4. The same directory accepted the intended key on retry. The strict publisher dry run verified that signature, its fingerprint and the fixture's source metadata.

The fixture used a tiny synthetic bundle and an isolated GPG home. Release archives, a production key, tag handling and uploads were outside the test. The temporary keyring was local to the test job.

[GitHub Actions run](https://github.com/sunnyriverr/btx/actions/runs/47986991511) · [Job](https://github.com/sunnyriverr/btx/actions/runs/47986991511/job/147209757795) · [Verified command output](qualification.log) · [Exact test](verify-real-gpg.py) · [Workflow source](https://github.com/sunnyriverr/btx/blob/abba2500648b34b629cb99d569627b01d73aaf5b/.github/workflows/session2-signer-qualification-1208.yml)
