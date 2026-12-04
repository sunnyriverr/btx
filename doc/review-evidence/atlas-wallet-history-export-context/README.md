# Atlas full wallet-history export context

Base `release-0.34.18` at `e9efdc52013879524c12dd68edcfbd7237255405`. Tested on macOS arm64 with Node 24.13.0. The existing DOM stub drives the Atlas wallet view with synthetic paginated reads and captures the CSV handed to the export bridge in memory.

Run from each checkout. Copy the candidate's updated `wallet-history-navigation.test.mjs` into the base checkout first.

```sh
node --test gui/atlas/tests/wallet-history-navigation.test.mjs \
  gui/atlas/tests/wallet-qt.test.mjs \
  gui/atlas/tests/wallet-overview-navigation.test.mjs \
  gui/atlas/tests/wallet-coin-selection-navigation.test.mjs
```

| Case | Original | Patched |
|---|---|---|
| Wallet changes while the first export page is pending | The old export requests the next page from the new wallet. The captured CSV contains records from both synthetic wallets. | No second read for the old export and no CSV export call. The new wallet's normal history read still runs. |
| The bridge reports a new connection generation while the first page is pending | The old export requests a second page and hands off a CSV. | The old export issues no second read or CSV export call. |
| The second native response has a new connection generation before the bridge's state updates | The export hands off a CSV. | The export drops the response and makes no CSV export call. |
| Wallet and connection stay current | Both pages belong to the selected wallet. One CSV includes 101 records. | Same. |
| Existing current-page navigation and CSV control | Passes. | Passes. |

Original **29 passed, 3 failed**. Patched **32 passed**. The test models the `epoch` field that both the [native read envelope](https://github.com/btxchain/btx/blob/e9efdc52013879524c12dd68edcfbd7237255405/gui/atlas/src-tauri/src/host.rs#L83-L92) and [demo bridge](https://github.com/btxchain/btx/blob/e9efdc52013879524c12dd68edcfbd7237255405/gui/atlas/web/core/bridge.js#L10-L14) return. The root-detachment guard was reviewed in source only. Native wallet/RPC use, the OS file-save dialog, and other platforms were outside the run.

[Original output](stock.txt) · [Patched output](candidate.txt) · [Source and runner provenance](source.txt)

Separate composition check on the same base: all 317 Atlas JavaScript tests passed with the history patch `ac282ea02436b8e344fdb2ad73ef2a26dd6c0956`, the address-book patch `6bccc2d321007bdbe6938dc98da7212a2ce73d05`, and the Network tip patch `7ce0a60dabc0c9880afcc0c70f4f6d60f1488252` applied together. [Composition log](composition.txt)
