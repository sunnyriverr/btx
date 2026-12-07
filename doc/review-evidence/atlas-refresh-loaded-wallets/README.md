# Atlas loaded wallet list

**Stock:** Open and Close succeeded in the fixture but Atlas kept the original selector options. The cancellation and abandoned-view controls passed.

**Candidate:** Open added the newly available wallet while preserving the selected wallet. Close removed the closed selection and its balance without selecting another wallet. All six tests passed. A declined approval kept the list and selection. Leaving the wallet page before the result prevented a refresh of the abandoned view. A mismatched connection response and a failed refresh both kept the previous selection, with a visible warning for the failed read.

On macOS ARM64 with Node 24.13.0, use Atlas from `1ad5770a6ad1002077295622e8663552e76e2d19`. For stock, overlay only `tests/wallet-loaded-list.test.mjs` from `397f16706c48c0dde3db504bc619c199dfd1925e`. Use that full commit for candidate. Run `node --test tests/wallet-loaded-list.test.mjs` from `gui/atlas` in each. All 268 tracked Atlas files matched the pinned release before the overlay. The candidate passed all 344 tests under `npm test` and 13 static checks under `npm run check`.

Two existing navigation fixtures now include the native epoch on wallet-list replies. The DOM fixture exercises the real wallet page and review dialog using simulated node and native replies for Open, Close and cancellation. Create, Restore and Migrate share the completion hook and were inspected in source. The run does not qualify an installed package, native UI, live RPC or any other operating system.

[Stock](stock.txt) · [Candidate](candidate.txt) · [Full suite](suite.txt)
