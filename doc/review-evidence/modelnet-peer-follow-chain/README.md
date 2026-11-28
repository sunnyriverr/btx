# Standalone ModelNet peer-follow smoke test

The same release helper ran the stock script and a candidate that adds `-pwcchain=regtest` to both launch commands. Each case used its own scratch directory. The seeder imported the same 10-byte model in both cases. The smoke test verifies that peer-follow is enabled and preserve-rare is off, then polls the fetcher's local catalog without calling `getmodel`.

| Script | Exit | Result |
| --- | --- | --- |
| Stock | 1 | After the existing acquisition deadline, the fetcher still held zero models. |
| Candidate | 0 | The model became local and seeded 5.076 seconds after readiness. |

The run used the unmodified helper from the v0.34.17 Linux CPU prerelease archive for [commit `d442b682`](https://github.com/btxchain/btx/pull/714#issuecomment-7239853086). SHA-256 of the archive was `8de184bbe81d7062cb216d5c6bc44df8908e10791e5d302f8f5216184e8055d5`. Both Linux x86-64 helper processes ran with Rosetta on Apple Silicon in an isolated Linux VM with Ubuntu 24.04.5 x86-64 userspace. The guest had no network adapter and used loopback. The test did not cover native x86-64 hardware, the macOS helper, a node-managed helper, mainnet, preserve-rare, or the full suite.

The entry point in each checkout was `MODELD=/artifacts/btx-0.34.17/bin/btx-modeld timeout --kill-after=5s 95s bash contrib/modelnet/e2e-peer-follow.sh`.

[Stock output](stock.log) · [Candidate output](candidate.log) · [Exit status and wall time](case-exits.log) · [Binary and script hashes](guest-identity.log) · [Machine-readable result](result.json)

Credit to [MendeMatthias](https://github.com/btxchain/btx/issues/946) for the original report and [Jarek (jarekpiot)](https://github.com/btxchain/btx/issues/946#issuecomment-7117859896) for the independent Linux confirmation.
