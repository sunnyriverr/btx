# Native wallet archive checksum

Candidate 16401a0eada5ff7fb0a125aec3cd60f28dd03bd5 targets release-0.34.17 at d442b6829da24f51bc3f58d360f3447abacbee94.

The shipped 0.34.17 Linux CPU tarball (SHA-256 8de184bbe81d7062cb216d5c6bc44df8908e10791e5d302f8f5216184e8055d5) ran on Ubuntu 24.04 x86-64 userspace under Rosetta. A fresh encrypted wallet on offline regtest exported a file using backupwalletbundlearchive. GNU sha256sum agreed on the original and an independent copy. Changing the last byte changed the checksum. The stock RPC returned SHA256(SHA256(file)) with the digest bytes reversed. The stock daemon loaded a wallet restored from the untouched copy. All wallets and archives were disposable.

On macOS arm64, Apple Clang compiled the complete modified backup.cpp to an object using headers from the target revision and a saved wallet-enabled Mac configuration. A standalone executable compiled the candidate hash statements and hex formatting from that source against BTX's SHA-256 and hex implementations. Its output agreed with GNU sha256sum on all three inputs in [the comparison](comparison.json). The six existing wallet_secure_backup_test.py wrapper tests passed. The changed functional script parsed.

The candidate daemon was not linked or run. The wallet_bundlearchive.py functional test and full suite were not run. Copy corruption was checked by comparing digests; only the untouched copy was restored. The change affects the RPC result and leaves serialized archives and restore validation alone.
