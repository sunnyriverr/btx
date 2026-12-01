# Independent runtime check of BTX autoupdate rollback backoff

The shipped BTX v0.34.18 Linux CPU daemon itself launched the installer on both sides. The failed fixture update caused a real health-probe failure and restored the previous daemon. The next automatic check on stock stopped the restored daemon and rolled back again. With #1054, two automatic checks reached the skip stage and the restored daemon kept PID 7412, its RPC endpoint and the original regtest tip.

| Observer | Stock | #1054 |
| --- | --- | --- |
| First restored daemon PID | 4184 | 7412 |
| Last healthy daemon PID | 5291 | 7412 |
| Stop stages | 2 | 1 |
| Rollback starts | 2 | 1 |
| Later checks skipped | 0 | 2 |
| Original tip, RPC and clean shutdown | Pass | Pass |

Tested `12d49e6a57db4233223b1e1587ab4bb709ec5969` and the installer at #1054 head `01f87cde0fff8ff43acd33c6693cde1c81fe634f`. Stock installer blob `279172ea9fe8c0361a6a142b360686d40f99de7b`. Patched blob `25cdc7fd2586353f61c3d31ffd7f19008c7861ee`. Published Linux CPU archive SHA-256 `2789f335e5a2fe923b611ebe7ff9d5379b62ec7c94dd591097e82236c4ea8e50`. Both setups ran the same archive in Ubuntu 24.04.5 x86-64 userspace under Rosetta in an offline ARM64 Linux VM. The signed fixture archive SHA-256 was `5551f0d7d77254922cb66159fff20bf165e61641fdc8624a87e889b8ff9146b7` on both sides.

The disposable fixture used loopback HTTP and a throwaway ML-DSA-44 key. Its replacement daemon exits when started. Its version probe succeeds so the installer reaches the activation and health probe stages. A signed launcher captured logs and invoked each exact installer. Neither installer was modified. The last healthy node responded at regtest genesis. Physical x86-64, an actual production update and waiting through the entire default backoff duration were outside the test.

[Stock result](stock-result.json) · [Stock stages](stock-status.log) · [Stock launcher PIDs](stock-launcher-pids.txt)

[Candidate result](patched-result.json) · [Candidate stages](patched-status.log) · [Candidate launcher PIDs](patched-launcher-pids.txt)
