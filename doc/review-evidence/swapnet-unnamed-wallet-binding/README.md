# swapnet: bind the unnamed native wallet explicitly

Base `6cec29758fc9388515a1fa90d6c9cd4992d5aae9`. Candidate `748b160e1a29c5a307ad9c014ab83be26ffaefa1`.

macOS ARM64 native daemon and CLI built from the saved cache in 57 Ninja actions. In the same disposable loopback regtest, stock failed a quote request with NATIVE_RPC after reporting the unnamed wallet loaded. The candidate returned a request ID and created the wallet's identity. Restart preserved that identity. Unloading the unnamed wallet with another wallet present kept its binding, and reloading restored readiness. No swaps, mempool entries or tip changes occurred. Targeted Python coverage passed 30 tests and 18 subtests.

Run `feature_swapnet_unnamed_wallet.py --descriptors` with the stock and candidate macOS ARM64 binaries. Run the Python modules `test_config_save_order.py`, `test_trade_preview_review.py` and `test_native_absence.py` on the candidate using the cached test dependencies.

Funded swaps, live Bitcoin, signed provider publication, other platforms and full functional suite.

- [before.log](before.log)
- [after.log](after.log)
- [python.log](python.log)
- [native-build.json](native-build.json)
