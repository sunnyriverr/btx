# Signed v0.34.17 to v0.34.18 upgrade

Independent test of [JPP's #1053](https://github.com/btxchain/btx/pull/1053) at `f47019475ce159251f2e96cac8161dcc82463ef6`, against the stock installer at `12d49e6a57db4233223b1e1587ab4bb709ec5969`.

Ubuntu 24.04.5 x86-64 userspace under Rosetta in an offline VM. The real v0.34.17 daemon launched the installer with `ml_dsa_44`. A loopback fixture served the manifest and the exact published v0.34.18 CPU archive, each signed with an ephemeral ML-DSA-44 key. The script served to the daemon only recorded the launch PID and scheme before executing the selected installer. Regtest was offline with wallets disabled.

| Installer | Verdict | Daemon RPC |
| --- | --- | --- |
| Stock | Refused the manifest signature before package retrieval or node stop | v0.34.17, PID 2805 before and after |
| #1053 | Verified and activated the prebuilt archive, then passed the installer health probe | v0.34.17 PID 2808 → v0.34.18 PID 4044 |

Both runs retained the same regtest genesis tip at height zero and shut down cleanly. The installed daemon SHA-256 matched the archive's daemon.

- v0.34.17 CPU archive SHA-256 `8de184bbe81d7062cb216d5c6bc44df8908e10791e5d302f8f5216184e8055d5`, packaged revision `d442b6829da24f51bc3f58d360f3447abacbee94`.
- v0.34.18 CPU archive SHA-256 `2789f335e5a2fe923b611ebe7ff9d5379b62ec7c94dd591097e82236c4ea8e50`, packaged revision `12d49e6a57db4233223b1e1587ab4bb709ec5969`.
- Installed `libexec/btxd.real` SHA-256 `d5c78a57e2d8aa7a5f7d56c1d82056beb252eb84a78cff74260d97409edae00e`.

The first patched attempt verified the manifest but exhausted guest scratch space during staging. The receipt above is from the patched-only retry using disk-backed scratch and a fresh ephemeral key. The stock result is from the original guest run. This check covers one alias with local test signatures. Production signing, populated datadirs, the other aliases and native x86-64 hardware are outside this receipt.
