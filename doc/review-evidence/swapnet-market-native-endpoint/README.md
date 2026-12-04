# Packaged SwapNet market CLI readbacks

The v0.34.18 Linux CPU archive from release commit `12d49e6a57db4233223b1e1587ab4bb709ec5969` matched SHA-256 `2789f335e5a2fe923b611ebe7ff9d5379b62ec7c94dd591097e82236c4ea8e50`. The guest checked the packaged launchers and underlying executables. The release daemon reports v0.34.18 and its bundled CLI reports v0.34.17.

The stock wrapper is `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`; the candidate wrapper is #1101 at `7a1e08df099b3ca84f7f3f103aa2bed5cd03085b`. No binaries were built from those wrapper revisions for this check.

In an Ubuntu 24.04.5 x86-64 guest on Apple Silicon (Rosetta), with no network adapter and no wallet, the stock wrapper exited 2 before dispatch on both non-default ports. The patched wrapper produced the same decoded status and offers as the bundled CLI. Port 25912 reported observe mode and no recovery lock. Port 25913 reported recovery and the lock. Both had zero offers and automatic spend. The daemons and guest all exited 0.

[Archive verification](archive-hash.log) · [Guest output](guest.log) · [Guest exit](vm-serial.log) · [Summary](result.json) · [Harness](readbacks.py)

- Observe: [stock parser](observe-stock-parser.json), [status via wrapper](observe-status-wrapper.json), [status via packaged CLI](observe-status-direct.json), [offers via wrapper](observe-offers-wrapper.json), [offers via packaged CLI](observe-offers-direct.json), [shutdown](observe-stop.json).
- Recovery: [stock parser](recovery-stock-parser.json), [status via wrapper](recovery-status-wrapper.json), [status via packaged CLI](recovery-status-direct.json), [offers via wrapper](recovery-offers-wrapper.json), [offers via packaged CLI](recovery-offers-direct.json), [shutdown](recovery-stop.json).

The test used only real regtest status/offers RPC calls and clean process lifecycle checks. Wallet actions, funded swaps, Windows and production were outside the test.
