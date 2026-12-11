# mining: keep a backend-pinned miner running through daemon warmup

macOS ARM64 with Python 3.12.12. The same loopback fixture failed at startup and after steady generation on stock. All six candidate tests passed. The miner requested no generation while warmup was active. Backend mismatch, excessive fallback and unrelated HTTP 500 still refused generation, and credential controls passed.

The launcher was real and the daemon replies and block markers were simulated. Real mining, GPU backends and a running BTX daemon were outside the test.

Base is [328acef6](https://github.com/btxchain/btx/commit/328acef6e3d9cfd8607e89fe70be5206a9720ee4). Run the same regression with `python3.12 -B test/util/mining_rpc_cookie_restart_test.py -v` from the stock or patched tree. The added test is applied identically to both trees.

[stock.log](stock.log) · [candidate.log](candidate.log)
