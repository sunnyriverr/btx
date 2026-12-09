# test: qualify Atlas templates on ModelNet-off builds

Release source `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `fd348e46786e254778f081cc3098874376a84813`.

On macOS ARM64 with retained wallet-enabled ModelNet-off node `6cec29758fc9388515a1fa90d6c9cd4992d5aae9`, stock reported 145 missing RPCs. This test passed with 115 checked and 145 optional methods skipped. Injected missing-required and wrong-arity controls failed as expected. Declaring that same binary ModelNet-on preserved all 145 failures.

The first two baseline setup attempts stopped before assertions because the retained embedded SwapNet lacked Python libraries and a listen override conflicted with the test framework bind. The measured stock, patch and control runs all used the same disposable regtest settings with SwapNet disabled, network activity disabled and the normal loopback bind preserved.

- [gate-stock-native.log](gate-stock-native.log)
- [gate-candidate-final.log](gate-candidate-final.log)
- [gate-negative.log](gate-negative.log)
- [gate-config-on-control.log](gate-config-on-control.log)

## Limits

A ModelNet-enabled binary, full functional suite, running Atlas UI, and Linux or Windows.
