# Atlas Sending address book

Base `release-0.34.18` at `e9efdc52013879524c12dd68edcfbd7237255405`. Tested on macOS arm64 using Node 24.13.0. The test invokes Atlas's wallet view with the existing DOM stub and synthetic wallet RPC responses.

Run these tests from each checkout. For the stock run, copy the candidate's new `wallet-address-book.test.mjs` to the baseline checkout before running.

```sh
node --test gui/atlas/tests/wallet-address-book.test.mjs \
  gui/atlas/tests/wallet-qt.test.mjs \
  gui/atlas/tests/wallet-overview-navigation.test.mjs \
  gui/atlas/tests/wallet-history-navigation.test.mjs \
  gui/atlas/tests/wallet-coin-selection-navigation.test.mjs
```

| Case | Original | Patched |
|---|---|---|
| Mixed label | Sending includes the receive entry and entries whose purpose is unknown or missing. | Sending includes only the explicitly send-purpose entry. Receiving keeps its own entry. |
| Normal recipient | The ordinary saved recipient and receiving address appear in their respective lists. | Same. |
| Send-label read fails | The error is shown and a wallet-owned grouping appears under Sending. | The error stays visible in Sending, and no wallet-owned grouping is requested. |

Original **29 passed, 2 failed**. Patched **31 passed**. Both runs include 28 pre-existing wallet tests. The matched runs use the same added test file after correcting fixture setup.

The fixture checks rendering and the requested read calls. Desktop and native wallet behavior, real addresses and label writes, transactions, and other platforms were outside this run.

[Original output](stock.txt) · [Patched output](candidate.txt) · [Source and runner provenance](source.txt)
