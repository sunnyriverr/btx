# mining: provision payout files for nested wallets

Release source `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `9bb34f03b0735bc651f8d47b0544a62352e5d106`.

Offline macOS ARM64 regtest using wallet-enabled binaries at `6cec2975`. Stock failed before handing off both nested wallets in a fresh results tree. The candidate wrote distinct payout files and each address belonged only to the selected wallet. Flat, pre-existing nested, and explicit-file setup stayed healthy. Supplying each saved address file on restart reused its address. The maintained Bash wrapper regression passed the two nested names including a path with spaces. The matched tests used `8dc361b2`; affected source and existing tests were byte-identical on the publication base.

Run `python3 test/util/mining_start_wallet_test.py` against both shell revisions. The [native driver](native.py) was run once per revision with verified input binaries: `python3 nested/native.py <retained-binaries> stock` or `candidate`. It expects the scripts at `nested/{stock,candidate}/contrib/mining/start-live-mining.sh` and the pinned input directory to contain `bin/`, `lib/` and `BINARY-INPUTS.json`. Both suites use an inert loop and normalize local temporary paths in published logs.

No actual mining, funded wallet, Linux/Windows test, official package, or full repository suite. The restart used the existing explicit-file option.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [native.py](native.py)
