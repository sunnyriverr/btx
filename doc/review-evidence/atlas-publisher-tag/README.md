# ci: publish Atlas binaries for the selected release tag

Stock staged three v0.34.16 filenames and asked a recorder to upload those bytes to v0.34.16 with replacement enabled. The candidate uses an explicit release tag, resolves the commit before checkout, derives all three filenames and refuses a moved tag or replacement. The fixture uses a local Git repository, synthetic binary bytes and a recorder in place of gh. These are not hosted runner or release asset results.

Base: `9bd47ea80070612eda68f838e0b680f0ac579592`. Candidate: `655df3e76b02c911e8c293c3e27b2a50f9963cb9`.

[stock-release.log](stock-release.log) · [candidate-release-final.log](candidate-release-final.log)

Limits: Hosted Actions dispatch, actual platform builds, official asset upload, release signing and installer behavior.
