# Bitcoin wallet setup status after explicit selection

Host and market RPC dispatch, policy validation, file-backed SQLite, vault initialization, restart and signer/watch selection ran on macOS ARM64 and Python 3.11.14. The Bitcoin and native RPC replies were controlled. The test begins with multiple loaded wallets, exercises a rejected selection and then an accepted selection. A separate invalid EVM policy contributes a real second startup error.

On stock (`12d49e6a57db4233223b1e1587ab4bb709ec5969`), the successful setup returned ready while the immediately following owner wallet-info still reported the original selection error. The same request on the candidate (`0c224074bc8236119a6c670b7bbaf41115e9053c`) cleared that error after saving. A refused setup retained both errors. Reopening selected the saved signer and watch wallet. The independently invalid EVM policy remained visible.

On the baseline, copy the candidate's changed `contrib/swapnet/tests/test_embedded_startup_failures.py` into the same path. From the repo root run:

```sh
python3 -m pytest -q --tb=short contrib/swapnet/tests/test_embedded_startup_failures.py
```

On the candidate also include `contrib/swapnet/tests/test_config_save_order.py`. The first run had one failure and three passes. All 22 focused test cases passed on the candidate. These fixture cases do not perform transactions. [Stock](before.log) · [Candidate](after.log)

## Native Core verification

The same stock and candidate Host code separately ran against verified Bitcoin Core 32.1.0 ARM64 through real loopback RPC. Each run created its own disconnected regtest daemon, two empty wallets and BTX SQLite state. The automatic endpoint locator was pinned to the disposable port, and the native BTX callback supplied the empty loaded-wallet list. Core mining sent one regtest coinbase to a script outside both wallets to end initial block download. No swap or payment was submitted. The wrong wallet was refused, both wallets had zero balance and the mempool stayed empty. No real BTX daemon, Atlas, or network settlement ran. The daemon was stopped and the disposable directory removed after each run.

[Stock Core receipt](native-before.json) · [Candidate Core receipt](native-after.json) · [Replay script](native_check.py)

From each checkout, use a Python with SwapNet dependencies and the retained binary matching the digest in the receipt. Supply the revision label `stock` or `candidate` as the final argument.

```sh
python3 native_check.py contrib/swapnet /path/to/bitcoind candidate
```
