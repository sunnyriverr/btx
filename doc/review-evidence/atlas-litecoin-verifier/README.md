# Atlas Litecoin verifier setup

Pinned baseline: BTX `release-0.34.18` at `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. This is source qualification on macOS arm64 with Node 24.13.0 and the repository's DOM stub. The bridge was simulated.

- [Stock](stock.log): the same six setup cases passed 2/6. Atlas lacked the Litecoin fields and review action. Bitcoin and EVM passed.
- [Candidate](candidate.log): 6/6 passed. The Litecoin form prepared the exact asset, RPC URL, and distinct wallet names. Blank cookie paths stayed omitted. Preparation did not execute. Simulated preparation and explicit-Continue errors remained visible, and the latter did not retry. Bitcoin and EVM payloads were unchanged.
- [Atlas source suite](atlas-suite.log): 270/270 passed. [Source and log digests](MANIFEST.json)

Reconstruction: copy the maintained `gui/atlas/tests/swapnet-verifier-setup.test.mjs` from the candidate into the baseline checkout, then run `node --test gui/atlas/tests/swapnet-verifier-setup.test.mjs` in both checkouts. Run `node --test gui/atlas/tests/*.test.mjs` on the candidate for the source suite. Local paths were removed from the retained verdict logs.

Packaged Atlas, native confirmation, a live verifier and trading were not tested here. Repch1c separately exercised Litecoin with real regtest nodes on this release-branch commit. The published v0.34.18 archive still points to `12d49e6a`. [Separate regtest evidence](https://github.com/btxchain/btx/pull/990#issuecomment-7393578210)
