# Atlas unnamed-wallet selection

[Stock](stock-native-matched.txt) passed 2/4. [Candidate](candidate-native-matched.txt) passed 4/4. The same disposable Mac regtest node listed an unnamed and a named wallet. Its root wallet request refused ambiguity. Atlas stock displayed no wallet after the unnamed option was selected. The candidate rendered the unnamed wallet's Overview. Named-wallet and no-wallet controls passed on both sides. The receiving action was exercised only with simulated cancellation and issued no write RPC.

The renderer ran under Node 24 with a DOM stub. A temporary Tauri invoke adapter passed reads through the actual JavaScript Bridge and a wrapper around the Atlas Rust RPC client to disposable BTX regtest. [Inputs and exact revisions](inputs.json). Credit the prior real backup/restore evidence in [#1280](https://github.com/btxchain/btx/pull/1280).

- [Renderer](js-qualified.log) · `node --test tests/*.test.mjs` from the tracked Atlas source, 354 passed.
- [Rust](rust-final.log) · `cargo test --offline --locked -p btx-atlas-core`, 60 passed.
- [Static](static-qualified.log) · `node tests/static-audit.mjs`, 13 passed.
- [Native compile](native-check.log) · `cargo check --offline --locked -p btx-atlas`, completed with an unchanged SwapNet invitation dead-code warning.

No native WebView dialog, actual Atlas restore, successful address creation, funded send, signing, broadcast or official installer was tested.
