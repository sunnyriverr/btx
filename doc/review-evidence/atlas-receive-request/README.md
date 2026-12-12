# Atlas receiving request regression

Base `328acef6e3d9cfd8607e89fe70be5206a9720ee4`. Candidate `07c768aa87e3be4bd633378f03f0d4ab98c53e9a`.

On macOS 26.7.3 arm64 with Node 24.13.0, the same three-case renderer test failed on stock when a pending 1.25 BTX request was edited to 9 BTX. The patch kept 1.25 BTX and the original label and message in the display, clipboard, QR input and history. Consecutive requests and the declined-review control passed on both revisions. The full Atlas JavaScript suite passed 363 tests and Atlas static checks passed 13.

## Reproduction

Use Node 24.13.0. Place the candidate test file in the base tree and run `node --test gui/atlas/tests/wallet-receive-request.test.mjs` on both revisions. The stock run should fail only the pending-reply case. The candidate should pass all three.

## Evidence

- [preflight.txt](preflight.txt)
- [stock-renderer.log](stock-renderer.log)
- [candidate-renderer.log](candidate-renderer.log)
- [candidate-suite.log](candidate-suite.log)
- [candidate-static.log](candidate-static.log)

## Limits

The renderer used a simulated native reply. No native Atlas launch, live wallet RPC, physical QR scan or payment was tested.
