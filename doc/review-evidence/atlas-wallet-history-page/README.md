# Atlas wallet history page and CSV

The unchanged Atlas history view failed the selected-page CSV assertion. The same regression and 19 existing wallet controls passed on the fixed view with zero skips. Tested on macOS 26.5.1 ARM64 using Node 24.13.0.

On the code branch, from the repository root with Node installed:

```sh
cd gui/atlas
node --test tests/wallet-history-navigation.test.mjs tests/wallet-qt.test.mjs
```

For a matched baseline, in a disposable checkout of the code branch use the tested base view, keeping the same regression:

```sh
git restore --source=12d49e6a57db4233223b1e1587ab4bb709ec5969 -- web/views/wallet.js
node --test tests/wallet-history-navigation.test.mjs
git restore -- web/views/wallet.js
```

The normal Atlas button handlers received simulated wallet reads. The fixture directly inspected the CSV passed to the export bridge. The native app, wallet daemon and file picker did not run. The commands above were replayed in a fresh sparse checkout of the pinned release with the exact patch. The tested code commit is 43d95e123478244e880e19a11d2fb52f7262ccc8.

[Unchanged view](before.log) · [Corrected view and controls](after.log)
