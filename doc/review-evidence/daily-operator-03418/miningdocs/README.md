# doc: match the mining guide to the v0.34.18 CPU archive

The archive guide listed two source-only scripts as bundled. Document the four shipped shell helpers, link the Python loop and health self-test, and give an extracted-archive example with the required binary paths and prerequisites.

Six static comparisons failed on the shipped README and passed on the revised guide against the published CPU archive and pinned helper sources. Archive SHA-256 was `2789f335e5a2fe923b611ebe7ff9d5379b62ec7c94dd591097e82236c4ea8e50`. No daemon, miner, wallet or backup command was run.

The observed archive contained 876 entries. The shipped guide matched Git blob `6531b7bdc19de654f6ca5ae0503ecf69c4139048`. The six checks cover the bundled list, source links, extracted binary paths, backup format, available help flags and the roadmap link. The digest list was unsigned.

## Reproduce

From a clean checkout at `12d49e6a57db4233223b1e1587ab4bb709ec5969`, set `evidence` to the absolute path of this evidence directory. Run each line separately so that an expected stock failure does not stop the comparison.

```sh
git apply --check "$evidence/change.patch"
git apply "$evidence/change.patch"
python3 "$evidence/check-guide.py" "$PWD" "$evidence"
```

Recorded outputs: [checks.json](checks.json). Paths in logs are abbreviated.
